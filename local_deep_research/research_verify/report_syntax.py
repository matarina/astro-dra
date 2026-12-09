"""Original Markdown coordinates and explicit numeric citations, not meaning.

Uses the application's installed CommonMark parser. A role never establishes
that a sentence is factual, relevant, supported, or safe to remove.
"""
from dataclasses import dataclass
import re

from markdown_it import MarkdownIt

from .textutil import extract_doi


BIBLIOGRAPHY_LABELS = {"sources", "references", "bibliography", "citations", "参考文献", "文献列表", "引用文献"}
NUMERIC_LABEL = re.compile(r"(?<!\[)(?:\[\[([0-9]+(?:\s*,\s*[0-9]+)*)\]\]|\[([0-9]+(?:\s*,\s*[0-9]+)*)\]|【([0-9]+(?:\s*,\s*[0-9]+)*)】)(?!\])")
_FULLWIDTH_NUMBER = r"[0-9０-９]+"
NUMERIC_LABEL_WITH_FULLWIDTH = re.compile(
    rf"{NUMERIC_LABEL.pattern}|(?<!［)［({_FULLWIDTH_NUMBER}(?:[ \t]*[,，][ \t]*{_FULLWIDTH_NUMBER})*)］(?!］)"
)
_URL = re.compile(r"https?://[^\s<>]+", re.I)


@dataclass(frozen=True)
class Block:
    start: int
    end: int
    kind: str
    context: str = ""


@dataclass(frozen=True)
class Bibliography:
    start: int
    heading_end: int
    end: int


@dataclass(frozen=True)
class Citation:
    start: int
    end: int
    indices: tuple[int, ...]


def _indices(match):
    return tuple(int(x.strip()) for x in re.split(r"[,，]", next(g for g in match.groups() if g is not None)))


def _parser():
    md = MarkdownIt("commonmark").enable("table")
    rules = dict(zip(md.inline.ruler.get_active_rules(), md.inline.ruler.getRules("")))
    for name in ("backticks", "link", "image", "autolink", "html_inline", "escape"):
        original = rules[name]
        def capture(state, silent, rule=original, name=name):
            start, before = state.pos, len(state.tokens)
            ok = rule(state, silent)
            record = state.env.get("_report_coordinates")
            if not ok or silent or record is None:
                return ok
            end = state.pos
            if name == "link":
                label_end = state.md.helpers.parseLinkLabel(state, start, True)
                match = NUMERIC_LABEL.fullmatch(state.src[start:label_end+1])
                if match and (start == 0 or state.src[start-1] != "["):
                    record["linked"].append(Citation(start, end, _indices(match)))
                # A complete numeric link is handled above. Other links and
                # destinations are literal markup, not nested citation syntax.
                record["protected"].append((start, end))
            elif name != "backticks" or any(t.type == "code_inline" for t in state.tokens[before:]):
                record["protected"].append((start, end))
            return ok
        md.inline.ruler.at(name, capture)
    return md


def _label(inline):
    return "".join(t.content for t in inline.children or [] if t.type == "text").strip().rstrip(":：").casefold()


def _plain_label(line):
    # A whole conventional label is an explicit serialization convention,
    # never a substring/topic match. It may be bold in generated Markdown.
    line = line.strip().rstrip(":：").strip()
    if line.startswith("**") and line.endswith("**"):
        line = line[2:-2].strip().rstrip(":：")
    return line.casefold() in BIBLIOGRAPHY_LABELS


_BIBLIOGRAPHY_ENTRY = re.compile(r"(?:[-*] +)?" + NUMERIC_LABEL.pattern + r"[ \t]+\S")
_FULLWIDTH_BIBLIOGRAPHY_ENTRY = re.compile(
    r"(?:[-*] +)?(?:" + NUMERIC_LABEL_WITH_FULLWIDTH.pattern + r")[ \t]+\S"
)
_BIBLIOGRAPHY_FIELD = re.compile(
    r"(?:URL|DOI|PMID|Status|Identity|Cited copy):\s+\S"
    r"|- Acquired supplementary material for \[\d+\]:\s+<https?://\S+>"
)


def _bibliography(report, start, heading_end, limit, *, fullwidth_brackets):
    """Recognize a conventional heading followed by serialized entries."""
    entry = _FULLWIDTH_BIBLIOGRAPHY_ENTRY if fullwidth_brackets else _BIBLIOGRAPHY_ENTRY
    end = heading_end
    has_entry = False
    for line in report[heading_end:limit].splitlines(keepends=True):
        value = line.strip()
        if entry.match(value):
            has_entry = True
        elif value and value != "**Sources with unconfirmed identity**":
            if not has_entry or not _BIBLIOGRAPHY_FIELD.match(value):
                break
        end += len(line)
    if has_entry:
        return Bibliography(start, heading_end, end)


def layout(report, *, include_env=False, require_entries=False, fullwidth_brackets=True,
           include_table_headers=False):
    """Return leaf-block spans and conventional bibliography sections."""
    md = _parser()
    env = {}
    tokens = md.parse(report, env)
    # CommonMark normalizes CRLF/CR/LF only. str.splitlines also splits PDF
    # form feeds and Unicode separators, shifting token.map off the raw text.
    lines = [m.group() for m in re.finditer(r"[^\r\n]*(?:\r\n|\r|\n|$)", report)
             if m.group()]
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1]+len(line))
    blocks, sections = [], []
    skipped = None
    if require_entries:
        # Limit parsing to the next top-level heading, even when it is nested
        # under the bibliography in the document's heading hierarchy.
        headings = iter([offsets[t.map[0]] for t in tokens
                         if t.type == "heading_open" and t.level == 0 and t.map])
        next_heading = next(headings, len(report))
    table_depth, table_header = 0, ""
    for i, token in enumerate(tokens):
        if token.map and require_entries:
            start, end = (offsets[n] for n in token.map)
            while next_heading <= start and next_heading < len(report):
                next_heading = next(headings, len(report))
            if sections and end <= sections[-1].end and start >= sections[-1].start:
                continue
        if token.type == "heading_open" and token.map:
            start, end = (offsets[n] for n in token.map)
            level = int(token.tag[1:])
            root = token.level == 0
            if root and skipped and (skipped[0] is None or level <= skipped[0]):
                sections.append(Bibliography(skipped[1], skipped[2], start))
                skipped = None
            if root and skipped is None and _label(tokens[i+1]) in BIBLIOGRAPHY_LABELS:
                if require_entries:
                    if section := _bibliography(report, start, end, next_heading, fullwidth_brackets=fullwidth_brackets):
                        sections.append(section)
                        continue
                else:
                    skipped = (level, start, end)
            if skipped is None:
                blocks.append(Block(start, end, "heading_candidate"))
        elif token.type == "table_open":
            table_depth += 1
            table_header = ""
        elif token.type == "table_close":
            table_depth -= 1
        elif token.type == "tr_open" and token.map:
            start, end = (offsets[n] for n in token.map)
            if tokens[i-1].type == "thead_open":
                table_header = report[start:end].strip()
                if include_table_headers and skipped is None:
                    blocks.append(Block(start, end, "table_header"))
            elif skipped is None:
                blocks.append(Block(start, end, "table_candidate", table_header))
        elif token.type in {"inline", "html_block"} and token.map and not table_depth:
            if token.type == "inline" and i and tokens[i-1].type == "heading_open":
                continue
            start, end = (offsets[n] for n in token.map)
            if skipped is None and token.type == "inline" and token.level <= 1 and _plain_label(lines[token.map[0]]):
                heading_end = offsets[token.map[0]+1]
                if require_entries:
                    if section := _bibliography(report, start, heading_end, next_heading, fullwidth_brackets=fullwidth_brackets):
                        sections.append(section)
                else:
                    skipped = (None, start, heading_end)
            if require_entries and sections and sections[-1].start <= start < sections[-1].end:
                start = sections[-1].end
            if skipped is None and start < end:
                if token.type != "html_block" or not token.content.lstrip().startswith("<!--"):
                    blocks.append(Block(start, end, "prose_candidate"))
    if skipped:
        sections.append(Bibliography(skipped[1], skipped[2], len(report)))
    return (blocks, sections, env) if include_env else (blocks, sections)


def inline_coordinates(text, env=None, *, wrapped_url_citations="enclosing"):
    """Protected inline syntax/URLs and numeric links in original coordinates."""
    md = _parser()
    record = {"protected": [], "linked": []}
    # Direct inline parsing avoids newline normalization changing CRLF offsets.
    md.inline.parse(text, md, {**(env or {}), "_report_coordinates": record}, [])
    cursor = 0
    pairs = {"(": ")", "（": "）"}
    while match := _URL.search(text, cursor):
        cursor = match.end()
        end = match.end()
        if wrapped_url_citations and match.start():
            opening = text[match.start() - 1]
            if (wrapped_url_citations == "enclosing" and opening not in pairs
                    and any(close in match[0] for close in pairs.values())):
                # A parenthetical can contain a description before its URL.
                stack = []
                line_start = text.rfind("\n", 0, match.start()) + 1
                for char in text[line_start:match.start()]:
                    if char in pairs:
                        stack.append(char)
                    elif stack and char == pairs[stack[-1]]:
                        stack.pop()
                opening = stack[-1] if stack else ""
            closing = pairs.get(opening)
            if closing:
                depth = 1
                for index in range(match.start(), end):
                    char = text[index]
                    if char == opening:
                        depth += 1
                    elif char == closing:
                        depth -= 1
                        if depth == 0:
                            end = index
                            if wrapped_url_citations == "enclosing":
                                cursor = index + 1
                            break
        while end > match.start() and text[end-1] in ".,;!?。！？":
            end -= 1
        record["protected"].append((match.start(), end))
    return record


_EXTENDED_NUMERIC_LABEL = re.compile(NUMERIC_LABEL.pattern.replace(r"\s*,\s*", r"\s*[,，]\s*"))
_EXTENDED_LABEL_WITH_FULLWIDTH = re.compile(NUMERIC_LABEL_WITH_FULLWIDTH.pattern.replace(r"\s*,\s*", r"\s*[,，]\s*"))

_RANGE_SEPARATOR = r"[ \t]*[-–—][ \t]*"
_LIST_ITEM = rf"[0-9]+(?:{_RANGE_SEPARATOR}[0-9]+)?"
_MIXED_LABEL = re.compile(
    rf"(?<!\[)(?:\[\[({_LIST_ITEM}(?:[ \t]*[,，][ \t]*{_LIST_ITEM})+)\]\]"
    rf"|\[({_LIST_ITEM}(?:[ \t]*[,，][ \t]*{_LIST_ITEM})+)\]"
    rf"|【({_LIST_ITEM}(?:[ \t]*[,，][ \t]*{_LIST_ITEM})+)】)(?!\])"
)
_FULLWIDTH_LIST_ITEM = rf"{_FULLWIDTH_NUMBER}(?:{_RANGE_SEPARATOR}{_FULLWIDTH_NUMBER})?"
_MIXED_LABEL_WITH_FULLWIDTH = re.compile(
    rf"{_MIXED_LABEL.pattern}|(?<!［)［({_FULLWIDTH_LIST_ITEM}(?:[ \t]*[,，][ \t]*{_FULLWIDTH_LIST_ITEM})+)］(?!］)"
)


def citations_in(text, env=None, *, extended=False, expand_ranges=True, expand_mixed=True,
                 wrapped_url_citations="enclosing", fullwidth_brackets=True):
    record = inline_coordinates(text, env, wrapped_url_citations=wrapped_url_citations)
    result = list(record["linked"])
    labels = _EXTENDED_NUMERIC_LABEL if extended else NUMERIC_LABEL
    if fullwidth_brackets:
        labels = _EXTENDED_LABEL_WITH_FULLWIDTH if extended else NUMERIC_LABEL_WITH_FULLWIDTH
    for match in labels.finditer(text):
        if any(start < match.end() and match.start() < end for start, end in record["protected"]):
            continue
        result.append(Citation(match.start(), match.end(), _indices(match)))
    if expand_ranges and expand_mixed:
        occupied = record["protected"] + [(item.start, item.end) for item in result]
        mixed = _MIXED_LABEL_WITH_FULLWIDTH if fullwidth_brackets else _MIXED_LABEL
        for match in mixed.finditer(text):
            if any(start < match.end() and match.start() < end for start, end in occupied):
                continue
            label = next(group for group in match.groups() if group is not None)
            # A comma distinguishes a list from a bracketed numeric interval.
            if not re.search(_RANGE_SEPARATOR, label):
                continue
            indices = []
            for item in re.split(r"[,，]", label):
                bounds = re.split(_RANGE_SEPARATOR, item.strip())
                try:
                    first, last = int(bounds[0]), int(bounds[-1])
                except ValueError:
                    break
                if not 0 <= last - first < 10_000 - len(indices):
                    break
                indices.extend(range(first, last + 1))
            else:
                result.append(Citation(match.start(), match.end(), tuple(dict.fromkeys(indices))))
    # Only join citations already identified by the Markdown parser. Literal
    # examples, link destinations and bibliography labels keep their semantics.
    result.sort(key=lambda item: item.start)
    if not expand_ranges:
        return result
    grouped = []
    for citation in result:
        if grouped and len(grouped[-1].indices) == len(citation.indices) == 1:
            previous = grouped[-1]
            first, last = previous.indices[0], citation.indices[0]
            separator = text[previous.end:citation.start]
            if re.fullmatch(_RANGE_SEPARATOR, separator):
                # Avoid expanding an unbounded integer interval from model text.
                if 0 <= last - first < 10_000:
                    grouped[-1] = Citation(previous.start, citation.end, tuple(range(first, last + 1)))
                    continue
        grouped.append(citation)
    return grouped


_REFERENCE_TABLE_HEADER = re.compile(
    r"^[ \t]*\|[ \t]*(id|source id|reference id|文献编号|来源编号)[ \t]*\|"
    r"[ \t]*(?:bibliographic information|bibliographic details|reference|文献信息|书目信息|题录)[ \t]*\|",
    re.I,
)
_REFERENCE_TABLE_ROW = re.compile(r"^[ \t]*\|[ \t]*([1-9][0-9]*)[ \t]*\|((?:\\[^\r\n]|[^|\\\r\n])*)\|")
_REFERENCE_TABLE_IDENTIFIERS = re.compile(r"\b(PMID|DOI)\s*[:：]?\s*([^\s;；,，]+)", re.I)


def citation_spans(report, *, require_entries=False, expand_ranges=True, expand_mixed=True,
                   wrapped_url_citations="enclosing", fullwidth_brackets=True, include_table_headers=False,
                   table_source_identities=None):
    blocks, _, env = layout(report, include_env=True, require_entries=require_entries,
                            fullwidth_brackets=fullwidth_brackets, include_table_headers=include_table_headers)
    result = []
    for block in blocks:
        text = report[block.start:block.end]
        spans = citations_in(
            text, env, extended=require_entries,
            expand_ranges=expand_ranges, expand_mixed=expand_mixed,
            wrapped_url_citations=wrapped_url_citations, fullwidth_brackets=fullwidth_brackets,
        )
        if (table_source_identities and block.kind == "table_candidate"
                and (header := _REFERENCE_TABLE_HEADER.match(block.context))
                and (row := _REFERENCE_TABLE_ROW.match(text))):
            # A bare ID is labeled only when this row's own bibliographic
            # cell contains the same explicit citation and matching identifiers.
            explicit = {i for c in spans if row.start(2) <= c.start < c.end <= row.end(2)
                        for i in c.indices}
            if len(explicit) == 1:
                index, = explicit
                identity = table_source_identities.get(index) or {}
                fields = _REFERENCE_TABLE_IDENTIFIERS.findall(row[2])
                declared = [(key.lower(), extract_doi(value) if key.lower() == "doi"
                             else value.rstrip(".);")) for key, value in fields]
                # A generic ID column also needs both identifier types.
                if (row[1] == str(index) and declared
                        and (header[1].casefold() != "id" or len({key for key, _ in declared}) == 2)
                        and all(value and value.casefold() == str(identity.get(key) or "").casefold()
                                for key, value in declared)):
                    spans.insert(0, Citation(row.start(1), row.end(1), (index,)))
        result.extend(Citation(block.start+c.start, block.start+c.end, c.indices) for c in spans)
    return result
