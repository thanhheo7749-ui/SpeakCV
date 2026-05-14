# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

from typing import Iterable



def _normalize_skills(skills: Iterable[str]) -> dict[str, str]:
    normalized = {}
    for skill in skills:
        cleaned = (skill or "").strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        normalized.setdefault(key, cleaned)
    return normalized



def build_interview_context(cv_skills: list[str], jd_skills: list[str]) -> dict:
    cv_map = _normalize_skills(cv_skills)
    jd_map = _normalize_skills(jd_skills)

    matched_keys = sorted(set(cv_map) & set(jd_map))
    missing_keys = sorted(set(jd_map) - set(cv_map))

    highlighted_strengths = [cv_map[key] for key in matched_keys[:3]]
    skill_gaps = [jd_map[key] for key in missing_keys]
    target_topics = skill_gaps[:3] if skill_gaps else highlighted_strengths[:3]

    return {
        "match_score": round(len(matched_keys) / max(len(jd_map), 1), 2),
        "highlighted_strengths": highlighted_strengths,
        "skill_gaps": skill_gaps,
        "target_topics": target_topics,
    }
