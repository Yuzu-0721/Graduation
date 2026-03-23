from __future__ import annotations

import json
import os
from copy import deepcopy
from typing import Any

import requests


def _to_bool(raw: str | None, default: bool = False) -> bool:
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


class DeepSeekPunctuationReviewer:
    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str,
        timeout_seconds: int = 45,
        apply_result: bool = False,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.apply_result = apply_result

    @classmethod
    def from_env(cls) -> "DeepSeekPunctuationReviewer | None":
        enabled = _to_bool(os.getenv("ENABLE_AI_PUNCT_REVIEW"), default=False)
        api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
        if not enabled or not api_key:
            return None

        base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        timeout_seconds = int(os.getenv("DEEPSEEK_TIMEOUT_SECONDS", "45"))
        apply_result = _to_bool(os.getenv("AI_PUNCT_APPLY_RESULT"), default=False)
        return cls(
            api_key=api_key,
            base_url=base_url,
            model=model,
            timeout_seconds=timeout_seconds,
            apply_result=apply_result,
        )

    def enhance_structured(self, structured: dict[str, Any]) -> dict[str, Any]:
        output = deepcopy(structured)
        output.setdefault("ai_assist", {})
        sections = output.get("sections") or []

        candidates = []
        for section_idx, section in enumerate(sections):
            issues: list[str] = section.get("issues") or []
            for issue_idx, issue in enumerate(issues):
                text = str(issue)
                if "此处不应包含英文标点符号" in text:
                    candidates.append(
                        {
                            "section_index": section_idx,
                            "issue_index": issue_idx,
                            "text": text,
                        }
                    )

        if not candidates:
            output["ai_assist"]["punctuation_review"] = {
                "model": self.model,
                "apply_result": self.apply_result,
                "enabled": True,
                "called": False,
                "reason": "no_punctuation_issues_detected",
                "reviewed_issue_count": 0,
            }
            return output

        # Limit cost and latency for very large reports.
        sliced = candidates[:80]
        review = self._review_issues([item["text"] for item in sliced])
        if not review:
            output["ai_assist"]["punctuation_review"] = {
                "model": self.model,
                "apply_result": self.apply_result,
                "enabled": True,
                "called": True,
                "reason": "ai_call_failed_or_empty",
                "reviewed_issue_count": len(sliced),
            }
            return output

        output["ai_assist"]["punctuation_review"] = {
            "model": self.model,
            "apply_result": self.apply_result,
            "enabled": True,
            "called": True,
            "reviewed_issue_count": len(sliced),
            "result": review,
        }

        if not self.apply_result:
            return output

        decisions = review.get("decisions") or []
        drop_ids = {
            int(item.get("id"))
            for item in decisions
            if str(item.get("action", "")).lower() == "drop"
            and str(item.get("id", "")).isdigit()
        }
        if not drop_ids:
            return output

        to_drop = set()
        for local_id in drop_ids:
            if local_id <= len(sliced):
                candidate = sliced[local_id - 1]
                to_drop.add((candidate["section_index"], candidate["issue_index"]))

        for section_idx, section in enumerate(output.get("sections", [])):
            raw_issues: list[str] = section.get("issues") or []
            filtered = [
                issue
                for issue_idx, issue in enumerate(raw_issues)
                if (section_idx, issue_idx) not in to_drop
            ]
            section["issues"] = filtered
            section["issue_count"] = len(filtered)
            section["status"] = "failed" if filtered else "passed"

        self._recalculate_summary(output)
        return output

    def _review_issues(self, issues: list[str]) -> dict[str, Any] | None:
        prompt = {
            "task": (
                "Review punctuation issues from a Chinese thesis checker. "
                "For each issue, decide keep or drop. "
                "Drop means it should not be considered an error "
                "(for example, punctuation in quoted English title, code, URL, formula, abbreviation)."
            ),
            "rules": [
                "Return strict JSON only.",
                "Do not change issue order.",
                "Only id/action/reason fields are required for each decision.",
                "action must be keep or drop.",
            ],
            "issues": [{"id": i + 1, "text": text} for i, text in enumerate(issues)],
            "output_schema": {
                "decisions": [
                    {"id": 1, "action": "keep", "reason": "short reason"},
                ],
                "summary": "one sentence",
            },
        }

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        body = {
            "model": self.model,
            "temperature": 0.1,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a strict JSON assistant for punctuation QA.",
                },
                {"role": "user", "content": json.dumps(prompt, ensure_ascii=False)},
            ],
        }

        try:
            resp = requests.post(
                url,
                headers=headers,
                json=body,
                timeout=self.timeout_seconds,
            )
            resp.raise_for_status()
            payload = resp.json()
            content = (
                payload.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
                .strip()
            )
            if not content:
                return None
            if content.startswith("```"):
                content = content.strip("`")
                if content.lower().startswith("json"):
                    content = content[4:].strip()
            return json.loads(content)
        except Exception:
            return None

    @staticmethod
    def _recalculate_summary(structured: dict[str, Any]) -> None:
        sections = structured.get("sections") or []
        issue_count = sum(int(s.get("issue_count", 0)) for s in sections)
        failed_section_count = sum(1 for s in sections if s.get("status") == "failed")
        structured["summary"] = {
            "section_count": len(sections),
            "failed_section_count": failed_section_count,
            "issue_count": issue_count,
            "has_issues": issue_count > 0,
        }
