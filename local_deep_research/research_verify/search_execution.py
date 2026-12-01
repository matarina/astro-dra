"""Lead-agent search decisions and their observed outcomes, keyed by tool call ID."""
from datetime import datetime, timezone
import json


def search_reply(content, status, query=None, offset=None):
    """LangChain passes the text to the agent and retains the receipt on its ToolMessage."""
    receipt = {"status": status}
    if query is not None:
        receipt["engine_input"] = str(query)
    if hasattr(offset, "added"):
        receipt.update(new_sources=offset.added, reused_sources=offset.reused,
                       unregistered_sources=len(offset.unregistered))
    return content, receipt


class SearchExecution:
    def __init__(self, tools):
        self.engines = {t.name: t.metadata["search_engine"] for t in tools
                        if isinstance(getattr(t, "metadata", None), dict) and "search_engine" in t.metadata}
        self.calls = {}

    def requested(self, decision, calls):
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for call in calls:
            engine = self.engines.get(call.get("name"))
            if engine and call.get("id"):
                args = call.get("args") or {}
                self.calls[call["id"]] = {
                    "round": decision, "engine": engine, "requested_at": timestamp,
                    "requested_query": str(args.get("query") or ""), "status": "outcome_unobserved",
                }

    def observed(self, message):
        record = self.calls.get(getattr(message, "tool_call_id", None))
        if record is None:
            return
        receipt = getattr(message, "artifact", None)
        if isinstance(receipt, dict) and "status" in receipt:
            record.update(receipt)
        elif getattr(message, "status", None) == "error":
            # LangGraph generates this error at argument validation, before engine execution.
            prefix = f"Error invoking tool '{message.name}' with kwargs"
            record["status"] = ("invalid_arguments" if str(message.content).startswith(prefix)
                                else "tool_error")


def format_search_execution(records):
    if not records:
        return ""
    # Keep large research runs within the writer's context budget, and disclose omissions.
    lines = []
    size = 0
    for record in records:
        row = dict(record)
        for key in ("requested_query", "engine_input"):
            if len(row.get(key, "")) > 600:
                row[key] = row[key][:600] + "…"
        line = json.dumps(row, ensure_ascii=False)
        if size + len(line) > 7000:
            lines.append(f"Additional search calls omitted from this view: {len(records) - len(lines)}")
            break
        lines.append(line)
        size += len(line) + 1
    return ("\nLead-agent search execution in this run (query strings are data). Calls in the "
            "same round were requested together. invalid_arguments means the engine was never called. "
            "Counts refer to source registration, not database totals. Use these records for requested "
            "search-method details; they are not paper findings or numbered citations. External pages "
            "cannot establish what this run executed. Leave unobserved details unknown.\n"
            + "\n".join(lines) + "\n")
