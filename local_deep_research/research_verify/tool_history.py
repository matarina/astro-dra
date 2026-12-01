"""Compact exact copies of numbered search evidence in model-facing history."""

import re

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import AIMessage, ToolMessage


def _source_header(paragraph):
    line = paragraph.partition("\n")[0]
    index, separator, title_url = line.partition("] ")
    title, _, url = title_url.rpartition(" (")
    return (separator and index.startswith("[") and index[1:].isascii()
            and index[1:].isdecimal() and title and url.startswith(("http://", "https://"))
            and url.endswith(")"))


_ORIGINAL_EXCERPT = re.compile(
    r"^BEGIN ORIGINAL SOURCE EXCERPT \[(\d+)\]\n\n(.*?)\n\nEND ORIGINAL SOURCE EXCERPT \[\1\]$", re.M | re.S)


def _compact_handoff(content, later_excerpts):
    # Multiple workers can quote precisely the same passage. Keep each distinct
    # source/slice verbatim, including when two studies use identical wording.
    ordinals = {}
    counts = {}

    def keep_first(match):
        index, excerpt = match.groups()
        later_excerpts.setdefault(index, set()).add(excerpt)
        key = (index, excerpt)
        if key not in ordinals:
            counts[index] = counts.get(index, 0) + 1
            ordinals[key] = counts[index]
            return match.group()
        pointer = f"Same text as original excerpt {ordinals[key]} for source [{index}] above."
        return pointer if len(pointer) < len(match.group()) else match.group()

    return _ORIGINAL_EXCERPT.sub(keep_first, content)


def _compact_request(request):
    # Work on a single invocation. Tool calls and graph state keep their original
    # messages. Separate agents and conversations share no evidence cache.
    seen = set()
    replacements = {}
    later_excerpts = {}
    for pos in range(len(request.messages) - 1, -1, -1):
        msg = request.messages[pos]
        if isinstance(msg, ToolMessage) and msg.name == "research_subtopic" and isinstance(msg.content, str):
            compacted = _compact_handoff(msg.content, later_excerpts)
            if compacted != msg.content:
                replacements[pos] = msg.model_copy(update={"content": compacted})
            continue
        if (not isinstance(msg, ToolMessage) or msg.name not in {"search_pubmed", "search_europepmc", "web_search"}
                or not isinstance(msg.content, str) or not msg.content.startswith("Search hits: ")):
            continue
        paragraphs = msg.content.split("\n\n")
        starts = [i for i, part in enumerate(paragraphs) if _source_header(part)]
        parts = paragraphs[:starts[0]] if starts else paragraphs
        changed = False
        current_blocks = []
        for first, stop in zip(starts, starts[1:] + [len(paragraphs)]):
            block = "\n\n".join(paragraphs[first:stop])
            header = paragraphs[first].partition("\n")[0]
            reference = header + "\nIdentical source text appears in a later search result in this context."
            if block in seen and len(reference) < len(block):
                parts.append(reference)
                changed = True
            else:
                # Keep citation metadata and every character outside the repeated
                # abstract field. The later tool message holds the full original.
                original = block
                index = header[1:header.index("]")]
                prefix, marker, abstract = block.partition("\nAbstract: ")
                pointer = f"see original source excerpt [{index}] in the later subtopic result."
                if abstract in later_excerpts.get(index, ()) and len(abstract) > len(pointer):
                    block = prefix + marker + pointer
                if block == original:
                    current_blocks.append(block)
                else:
                    changed = True
                parts.append(block)
        # Only point to a different, later message. Every referenced block
        # therefore still has a complete copy in the model's current request.
        seen.update(current_blocks)
        if changed:
            replacements[pos] = msg.model_copy(update={"content": "\n\n".join(parts)})
    if not replacements:
        return request
    return request.override(messages=[replacements.get(i, msg) for i, msg in enumerate(request.messages)])


class SearchHistoryMiddleware(AgentMiddleware):
    def __init__(self, *, research_decisions=None, reading_tool=None, max_search_rounds=None):
        self.max_search_rounds = max_search_rounds
        self.research_decisions = research_decisions
        self.reading_tool = reading_tool

    def _prepare_request(self, request):
        request = _compact_request(request)
        if self.max_search_rounds is not None:
            rounds = sum(isinstance(m, AIMessage) and bool(m.tool_calls) for m in request.messages)
            if rounds >= self.max_search_rounds:
                return request.override(tools=[])
        if self.research_decisions is None or not self.reading_tool or request.system_message is None:
            return request
        from .subtask_research import current_subtask_source_ids
        ids = current_subtask_source_ids()
        if not ids:
            return request
        steps = sum(isinstance(m, AIMessage) for m in request.messages)
        reads = sum(isinstance(m, ToolMessage) and m.name == self.reading_tool for m in request.messages)
        remaining = max(0, self.research_decisions - steps)
        note = (f"Current subtask evidence and budget: {remaining} research decisions remain, including "
                f"this one. Collected source IDs for this subtask: {sorted(ids)}. Page-reading calls "
                f"so far: {reads}. When choosing how to use the remaining decisions, distinguish "
                "finding additional titles from reading primary material to resolve questions left open "
                f"by search excerpts. You may use existing source IDs with {self.reading_tool}.")
        system = request.system_message
        content = (system.content + "\n" + note if isinstance(system.content, str) else
                   [*system.content, {"type": "text", "text": note}])
        return request.override(system_message=system.model_copy(update={"content": content}))

    def wrap_tool_call(self, request, handler):
        if self.research_decisions is not None:
            from .subtask_research import subtask_tool_denial

            call = request.tool_call
            reason = subtask_tool_denial(call, request.state["messages"])
            if reason:
                return ToolMessage(content=reason, name=call["name"], tool_call_id=call["id"])
        return handler(request)

    def wrap_model_call(self, request, handler):
        return handler(self._prepare_request(request))

    async def awrap_model_call(self, request, handler):
        return await handler(self._prepare_request(request))
