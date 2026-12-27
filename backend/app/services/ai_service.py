"""Google Gemini AI integration with transparent, clearly labelled Demo Mode fallback.

Never invents user qualifications or pretends sample/demo results are live AI responses.
"""

import json
import logging
import re
from typing import Any, Optional

from app.config import settings
from app.services.career_data import (
    CAREER_CATALOG,
    get_career_entry,
    normalize_skill,
    skills_match,
)
from app.services.resume_service import (
    detect_resume_sections,
    extract_education_snippet,
    extract_project_hints,
    extract_skills_from_text,
)

logger = logging.getLogger("skillpath.ai")


def _extract_json_block(raw_text: str) -> Any:
    text = (raw_text or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Try locating first JSON object or array
    obj_match = re.search(r"(\{[\s\S]*\}|\[[\s\S]*\])", text)
    if obj_match:
        return json.loads(obj_match.group(1))
    raise ValueError("Model response did not contain valid JSON.")


def _call_gemini(prompt: str, system_instruction: str = "", expect_json: bool = False) -> tuple[bool, Any, str]:
    """Call Google Gemini API.

    Returns: (used_live_ai, result, notice_message)
    """
    if not settings.ai_configured:
        return (
            False,
            None,
            "Demo Mode: GEMINI_API_KEY is not configured in backend/.env. Showing clearly labelled structured sample guidance.",
        )

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        config_kwargs: dict[str, Any] = {"temperature": 0.4}
        if system_instruction:
            config_kwargs["system_instruction"] = system_instruction
        if expect_json:
            config_kwargs["response_mime_type"] = "application/json"

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(**config_kwargs),
        )
        raw_text = (getattr(response, "text", None) or "").strip()
        if not raw_text:
            raise ValueError("Empty response received from Gemini API.")

        if expect_json:
            parsed = _extract_json_block(raw_text)
            return True, parsed, ""
        return True, raw_text, ""
    except Exception as exc:
        logger.warning("Gemini API call failed: %s", type(exc).__name__)
        return (
            False,
            None,
            "Live Gemini API is currently unavailable. Falling back to clearly labelled Demo Mode results. Check your GEMINI_API_KEY and network connection.",
        )


def is_tamil_text(text: str) -> bool:
    return bool(re.search(r"[\u0B80-\u0BFF]", text or ""))


# ---------------------------------------------------------------------------
# 1. Career Recommendations
# ---------------------------------------------------------------------------

def recommend_careers(profile_data: dict[str, Any], extra_context: str = "") -> dict[str, Any]:
    skills_list = list(set(profile_data.get("technical_skills", []) + profile_data.get("programming_languages", [])))
    interests = profile_data.get("interests", [])
    dept = profile_data.get("department", "")
    goals = profile_data.get("career_goals", "")

    prompt = f"""
You are SkillPath AI, an honest and practical college career advisor.
Recommend 4 suitable career paths for this student based strictly on their profile.
Do NOT promise or guarantee career outcomes or salaries.

Student Profile:
- Department: {dept or 'Not specified'}
- Academic Year: {profile_data.get('academic_year') or 'Not specified'}
- Knowledge Level: {profile_data.get('knowledge_level') or 'Beginner'}
- Technical Skills: {', '.join(profile_data.get('technical_skills', [])) or 'None listed'}
- Programming Languages: {', '.join(profile_data.get('programming_languages', [])) or 'None listed'}
- Interests: {', '.join(interests) or 'Not specified'}
- Preferred Career: {profile_data.get('preferred_career') or 'Open'}
- Career Goals: {goals or 'Not specified'}
- Additional Context: {extra_context or 'None'}

Choose from or closely align with: Software Developer, Full Stack Developer, Data Analyst, AI/ML Engineer, Embedded Systems Engineer, Cybersecurity Engineer, Cloud Engineer, UI/UX Designer.

Return strictly valid JSON with this shape:
{{
  "recommendations": [
    {{
      "career_title": "string",
      "match_score": 0,
      "description": "string",
      "reason": "Clear explanation grounded in this student's profile",
      "required_skills": ["string"],
      "programming_languages": ["string"],
      "tools_technologies": ["string"],
      "suggested_projects": ["string"],
      "learning_resources": [{{"title": "string", "url": "https://...", "type": "Course|Docs|Guide"}}],
      "possible_roles": ["string"]
    }}
  ]
}}
"""
    live, parsed, notice = _call_gemini(prompt, expect_json=True)
    if live and isinstance(parsed, dict) and isinstance(parsed.get("recommendations"), list) and parsed["recommendations"]:
        recs = []
        for item in parsed["recommendations"][:6]:
            recs.append({
                "career_title": str(item.get("career_title", "Software Developer"))[:150],
                "match_score": max(30.0, min(98.0, float(item.get("match_score", 70)))),
                "description": str(item.get("description", "")),
                "reason": str(item.get("reason", "")),
                "required_skills": [str(x) for x in item.get("required_skills", [])[:15]],
                "programming_languages": [str(x) for x in item.get("programming_languages", [])[:8]],
                "tools_technologies": [str(x) for x in item.get("tools_technologies", [])[:10]],
                "suggested_projects": [str(x) for x in item.get("suggested_projects", [])[:6]],
                "learning_resources": item.get("learning_resources", [])[:5],
                "possible_roles": [str(x) for x in item.get("possible_roles", [])[:6]],
            })
        return {"recommendations": recs, "is_demo_mode": False, "notice": ""}

    # Profile-responsive Demo Mode scoring
    scored = []
    combined_text = " ".join(interests + [dept, goals, profile_data.get("preferred_career", ""), extra_context]).lower()
    for title, info in CAREER_CATALOG.items():
        skill_hits = [req for req in info["required_skills"] if any(skills_match(us, req) for us in skills_list)]
        interest_hits = [kw for kw in info["interest_keywords"] if kw in combined_text]
        pref_bonus = 20 if profile_data.get("preferred_career", "").strip().lower() == title.lower() else 0
        dept_bonus = 10 if (
            ("ece" in dept.lower() or "eee" in dept.lower() or "electronics" in dept.lower()) and title == "Embedded Systems Engineer"
        ) or (
            ("cs" in dept.lower() or "computer" in dept.lower() or "it" in dept.lower()) and title in ("Full Stack Developer", "Software Developer", "AI/ML Engineer")
        ) or (
            ("data" in dept.lower() or "math" in dept.lower() or "stat" in dept.lower()) and title in ("Data Analyst", "AI/ML Engineer")
        ) else 0

        score = min(94.0, 42.0 + (len(skill_hits) / max(len(info["required_skills"]), 1)) * 35.0 + min(len(interest_hits) * 6, 18) + pref_bonus + dept_bonus)
        if skill_hits and interest_hits:
            reason = (
                f"Matches your listed skills ({', '.join(skill_hits[:4])}) and aligns with your interests/goals around "
                f"{', '.join(interest_hits[:3])}. Treat this as exploratory guidance, not a guaranteed outcome."
            )
        elif skill_hits:
            reason = (
                f"Builds directly on skills already on your profile ({', '.join(skill_hits[:4])}). "
                f"Add interests and goals to refine this match further."
            )
        elif interest_hits:
            reason = (
                f"Strongly aligned with your stated interests ({', '.join(interest_hits[:3])}) "
                f"and suitable to start from your current {profile_data.get('knowledge_level', 'Beginner')} level."
            )
        else:
            reason = (
                f"Popular foundational option for college students in {dept or 'technology'} looking to explore "
                f"practical, project-based growth. Update your skills and interests for tighter personalization."
            )

        scored.append((score, {
            "career_title": title,
            "match_score": round(score, 1),
            "description": info["description"],
            "reason": reason,
            "required_skills": info["required_skills"],
            "programming_languages": info["programming_languages"],
            "tools_technologies": info["tools_technologies"],
            "suggested_projects": info["suggested_projects"],
            "learning_resources": info["learning_resources"],
            "possible_roles": info["possible_roles"],
        }))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return {
        "recommendations": [item for _, item in scored[:4]],
        "is_demo_mode": True,
        "notice": notice,
    }


# ---------------------------------------------------------------------------
# 2. Resume Analyzer & JD Comparison
# ---------------------------------------------------------------------------

def analyze_resume_text(extracted_text: str, target_career: str = "") -> dict[str, Any]:
    detected_skills = extract_skills_from_text(extracted_text)
    present_sections, missing_sections = detect_resume_sections(extracted_text)
    edu_lines = extract_education_snippet(extracted_text)
    project_hints = extract_project_hints(extracted_text)

    prompt = f"""
Analyze the following college student resume strictly based ONLY on the text provided.
Do NOT invent, assume, or fabricate qualifications, projects, metrics, or experience not written in the resume.

Target Career (optional): {target_career or 'General Software / Tech'}

Resume Text:
\"\"\"
{extracted_text[:12000]}
\"\"\"

Return strictly valid JSON:
{{
  "score": 0,
  "score_breakdown": {{"content_clarity": 0, "skills_coverage": 0, "structure_sections": 0, "project_impact": 0}},
  "technical_skills": ["only skills actually present in text"],
  "education": ["factual education entries from text"],
  "projects_and_experience": ["factual project or internship items from text"],
  "present_sections": ["string"],
  "missing_sections": ["string"],
  "strengths": ["string"],
  "suggestions": ["specific, actionable improvement suggestions without inventing facts"]
}}
"""
    live, parsed, notice = _call_gemini(prompt, expect_json=True)
    if live and isinstance(parsed, dict):
        score = max(10.0, min(100.0, float(parsed.get("score", 60))))
        return {
            "score": round(score, 1),
            "analysis": {
                "score_breakdown": parsed.get("score_breakdown", {}),
                "technical_skills": [str(x) for x in parsed.get("technical_skills", detected_skills)[:30]],
                "education": [str(x) for x in parsed.get("education", edu_lines)[:8]],
                "projects_and_experience": [str(x) for x in parsed.get("projects_and_experience", project_hints)[:10]],
                "present_sections": [str(x) for x in parsed.get("present_sections", present_sections)],
                "missing_sections": [str(x) for x in parsed.get("missing_sections", missing_sections)],
                "strengths": [str(x) for x in parsed.get("strengths", [])[:6]],
                "suggestions": [str(x) for x in parsed.get("suggestions", [])[:8]],
                "word_count": len(extracted_text.split()),
            },
            "is_demo_mode": False,
            "notice": "",
        }

    # Honest heuristic fallback (extracts only real content from the uploaded PDF)
    word_count = len(extracted_text.split())
    section_score = round((len(present_sections) / max(len(present_sections) + len(missing_sections), 1)) * 100)
    skills_score = min(100, len(detected_skills) * 10)
    clarity_score = 85 if 220 <= word_count <= 750 else (65 if word_count >= 120 else 45)
    project_score = min(100, 30 + len(project_hints) * 18) if project_hints else 25
    overall = round(section_score * 0.30 + skills_score * 0.25 + clarity_score * 0.20 + project_score * 0.25, 1)

    strengths = []
    if len(detected_skills) >= 5:
        strengths.append(f"Lists {len(detected_skills)} recognizable technical skills clearly.")
    if "Education" in present_sections:
        strengths.append("Education section is present and readable by automated parsers.")
    if "Projects" in present_sections:
        strengths.append("Includes project entries demonstrating applied learning.")
    if not strengths:
        strengths.append("PDF text extracted cleanly and is readable without OCR.")

    suggestions = []
    for sec in missing_sections:
        suggestions.append(f"Consider adding a dedicated '{sec}' section to improve completeness.")
    if len(detected_skills) < 5:
        suggestions.append("Highlight specific technical tools, languages, and frameworks you genuinely used in coursework or projects.")
    if not re.search(r"\b\d+%|\b\d+\+|\bimproved\b|\breduced\b|\bbuilt\b", extracted_text.lower()):
        suggestions.append("Use strong action verbs and measurable results (only where truthful) in project bullet points.")
    if word_count < 150:
        suggestions.append("Resume appears brief; expand your project descriptions with problem, stack, and outcome.")
    elif word_count > 900:
        suggestions.append("Resume may be too long for a typical student profile; aim for a crisp 1-page layout.")

    return {
        "score": overall,
        "analysis": {
            "score_breakdown": {
                "content_clarity": clarity_score,
                "skills_coverage": skills_score,
                "structure_sections": section_score,
                "project_impact": project_score,
            },
            "technical_skills": detected_skills,
            "education": edu_lines if edu_lines else ["No explicit education line detected in extracted text."],
            "projects_and_experience": project_hints if project_hints else ["No dedicated project section lines detected."],
            "present_sections": present_sections,
            "missing_sections": missing_sections,
            "strengths": strengths,
            "suggestions": suggestions,
            "word_count": word_count,
        },
        "is_demo_mode": True,
        "notice": notice,
    }


def compare_resume_with_jd(resume_text: str, job_description: str) -> dict[str, Any]:
    resume_skills = extract_skills_from_text(resume_text)
    jd_skills = extract_skills_from_text(job_description)

    prompt = f"""
Compare the student's resume with the job description strictly using facts present in the resume.
Do NOT claim the student has skills that are not in the resume.

Resume Text:
\"\"\"
{resume_text[:10000]}
\"\"\"

Job Description:
\"\"\"
{job_description[:6000]}
\"\"\"

Return strictly valid JSON:
{{
  "match_percentage": 0,
  "matching_skills": ["string"],
  "missing_skills": ["string"],
  "relevant_keywords": ["important terms from JD"],
  "recommendations": ["truthful ways to tailor resume or bridge gaps"]
}}
"""
    live, parsed, notice = _call_gemini(prompt, expect_json=True)
    if live and isinstance(parsed, dict):
        return {
            "comparison": {
                "match_percentage": round(max(0.0, min(100.0, float(parsed.get("match_percentage", 0)))), 1),
                "matching_skills": [str(x) for x in parsed.get("matching_skills", [])[:25]],
                "missing_skills": [str(x) for x in parsed.get("missing_skills", [])[:25]],
                "relevant_keywords": [str(x) for x in parsed.get("relevant_keywords", [])[:20]],
                "recommendations": [str(x) for x in parsed.get("recommendations", [])[:8]],
            },
            "is_demo_mode": False,
            "notice": "",
        }

    matching = [s for s in jd_skills if any(skills_match(rs, s) for rs in resume_skills)]
    missing = [s for s in jd_skills if not any(skills_match(rs, s) for rs in resume_skills)]

    stop_words = {"with", "that", "this", "from", "have", "will", "your", "team", "work", "experience", "strong", "ability", "using", "knowledge", "good", "must", "preferred", "role", "years"}
    jd_words = re.findall(r"\b[A-Za-z][A-Za-z0-9+#.-]{3,}\b", job_description)
    freq: dict[str, int] = {}
    for w in jd_words:
        low = w.lower()
        if low not in stop_words:
            freq[w] = freq.get(w, 0) + 1
    top_keywords = [k for k, _ in sorted(freq.items(), key=lambda kv: kv[1], reverse=True)[:12]]

    if jd_skills:
        pct = round((len(matching) / len(jd_skills)) * 100, 1)
    else:
        resume_low = resume_text.lower()
        kw_hits = sum(1 for k in top_keywords if k.lower() in resume_low)
        pct = round((kw_hits / max(len(top_keywords), 1)) * 100, 1)

    recs = []
    if missing:
        recs.append(f"Build a small practical project or practice exercise covering: {', '.join(missing[:4])}.")
        recs.append("Only add missing skills to your resume after you gain hands-on familiarity with them.")
    if matching:
        recs.append(f"Emphasize your verified strengths ({', '.join(matching[:4])}) near the top of your skills section.")
    recs.append("Mirror exact phrasing from the job description where it accurately reflects your coursework or projects.")

    return {
        "comparison": {
            "match_percentage": pct,
            "matching_skills": matching,
            "missing_skills": missing,
            "relevant_keywords": top_keywords,
            "recommendations": recs,
        },
        "is_demo_mode": True,
        "notice": notice,
    }


# ---------------------------------------------------------------------------
# 3. Personalized Learning Roadmap
# ---------------------------------------------------------------------------

def generate_roadmap(
    career_goal: str,
    existing_skills: list[str],
    missing_skills: list[str],
    knowledge_level: str,
    available_hours_per_week: float,
) -> dict[str, Any]:
    canonical_career, info = get_career_entry(career_goal)

    prompt = f"""
Create a personalized, step-by-step learning roadmap for a college student targeting "{career_goal or canonical_career}".
Tailor topics to skip or condense skills they already know and emphasize missing skills.

Student Context:
- Target Career: {career_goal or canonical_career}
- Existing Skills: {', '.join(existing_skills) or 'None listed'}
- Priority Missing Skills: {', '.join(missing_skills) or 'To be determined'}
- Current Level: {knowledge_level}
- Available Time: {available_hours_per_week} hours/week

Produce 8 to 10 ordered learning topics tailored specifically to this career (never generic boilerplate).
Return strictly valid JSON:
{{
  "title": "string",
  "summary": "string",
  "estimated_weeks": 12,
  "topics": [
    {{
      "order_index": 1,
      "title": "string",
      "description": "string",
      "objectives": ["string", "string", "string"],
      "estimated_duration": "1 week",
      "difficulty": "Beginner|Intermediate|Advanced",
      "resources": [{{"title": "string", "url": "https://...", "type": "Docs|Course|Practice"}}],
      "exercises": ["string", "string"],
      "mini_projects": ["string"]
    }}
  ]
}}
"""
    live, parsed, notice = _call_gemini(prompt, expect_json=True)
    if live and isinstance(parsed, dict) and isinstance(parsed.get("topics"), list) and len(parsed["topics"]) >= 4:
        topics = []
        for idx, t in enumerate(parsed["topics"][:12], start=1):
            topics.append({
                "order_index": idx,
                "title": str(t.get("title", f"Module {idx}"))[:200],
                "description": str(t.get("description", "")),
                "objectives": [str(x) for x in t.get("objectives", [])[:5]],
                "estimated_duration": str(t.get("estimated_duration", "1 week"))[:80],
                "difficulty": str(t.get("difficulty", knowledge_level)) if t.get("difficulty") in ("Beginner", "Intermediate", "Advanced") else "Intermediate",
                "resources": t.get("resources", [])[:4],
                "exercises": [str(x) for x in t.get("exercises", [])[:4]],
                "mini_projects": [str(x) for x in t.get("mini_projects", [])[:3]],
            })
        return {
            "career_goal": career_goal or canonical_career,
            "title": str(parsed.get("title", f"{career_goal or canonical_career} Personalized Roadmap"))[:200],
            "summary": str(parsed.get("summary", "")),
            "estimated_weeks": max(2, min(52, int(parsed.get("estimated_weeks", 12)))),
            "topics": topics,
            "is_demo_mode": False,
            "notice": "",
        }

    # Tailored Demo Mode roadmap built from the specific career's catalog
    base_topics = info["roadmap_topics"]
    resources_pool = info["learning_resources"]
    scale_factor = 10.0 / max(available_hours_per_week, 2.0)

    # Personalize: if Advanced/Intermediate and student already knows a topic, condense description
    topics = []
    for idx, (title, desc, objectives, base_dur, diff) in enumerate(base_topics, start=1):
        already_knows = any(skills_match(us, title) or normalize_skill(us) in title.lower() for us in existing_skills)
        adj_desc = (
            f"{desc} (Fast-track review: your profile indicates existing exposure here.)"
            if already_knows
            else desc
        )
        duration_label = "Quick review (2–3 days)" if already_knows else (
            f"{base_dur} (paced for {available_hours_per_week:.0f} hrs/wk)" if abs(scale_factor - 1.0) > 0.25 else base_dur
        )
        res = resources_pool[(idx - 1) % len(resources_pool)]
        topics.append({
            "order_index": idx,
            "title": title,
            "description": adj_desc,
            "objectives": objectives,
            "estimated_duration": duration_label[:80],
            "difficulty": diff,
            "resources": [res],
            "exercises": [
                f"Complete 3 hands-on practice drills covering {title}.",
                f"Write short revision notes summarizing key pitfalls in {title}.",
            ],
            "mini_projects": [
                f"Build a focused mini-lab applying {title} toward {canonical_career}."
            ],
        })

    estimated_weeks = max(4, min(36, round(len(topics) * 1.4 * min(max(scale_factor, 0.5), 2.5))))
    return {
        "career_goal": career_goal or canonical_career,
        "title": f"{career_goal or canonical_career} Learning Roadmap",
        "summary": (
            f"Tailored for a {knowledge_level}-level learner dedicating {available_hours_per_week:.0f} hrs/week. "
            f"Prioritizes missing skills ({', '.join(missing_skills[:4]) or 'core fundamentals'}) while adapting topics you already know."
        ),
        "estimated_weeks": estimated_weeks,
        "topics": topics,
        "is_demo_mode": True,
        "notice": notice,
    }


# ---------------------------------------------------------------------------
# 4. Skill Gap Analysis Recommendations
# ---------------------------------------------------------------------------

def generate_skill_gap_recommendations(career_goal: str, existing: list[str], missing: list[str], weak: list[str]) -> dict[str, Any]:
    prompt = f"""
Give concise, prioritized study recommendations for a student targeting "{career_goal}".
Existing skills: {', '.join(existing) or 'None'}
Missing skills: {', '.join(missing) or 'None'}
Beginner-level skills needing reinforcement: {', '.join(weak) or 'None'}

Return strictly valid JSON:
{{
  "summary": "string",
  "recommendations": [
    {{"skill": "string", "priority": "High|Medium|Low", "action_plan": "string"}}
  ]
}}
"""
    live, parsed, notice = _call_gemini(prompt, expect_json=True)
    if live and isinstance(parsed, dict) and isinstance(parsed.get("recommendations"), list):
        return {
            "summary": str(parsed.get("summary", "")),
            "recommendations": parsed["recommendations"][:8],
            "is_demo_mode": False,
            "notice": "",
        }

    recs = []
    for skill in missing[:4]:
        recs.append({
            "skill": skill,
            "priority": "High",
            "action_plan": f"Start with core fundamentals of {skill}, then build one small hands-on exercise within the next 7 days.",
        })
    for skill in weak[:3]:
        recs.append({
            "skill": skill,
            "priority": "Medium",
            "action_plan": f"Move {skill} from Beginner to Intermediate by implementing a real mini-feature and reviewing common mistakes.",
        })
    if not recs:
        recs.append({
            "skill": "Capstone & System Practice",
            "priority": "Medium",
            "action_plan": f"Your profile covers most core {career_goal} skills. Focus on building a polished end-to-end portfolio project and mock interviews.",
        })

    return {
        "summary": (
            f"You currently cover {len(existing)} core requirement(s) for {career_goal}, "
            f"with {len(missing)} missing skill(s) to prioritize next."
        ),
        "recommendations": recs,
        "is_demo_mode": True,
        "notice": notice,
    }


# ---------------------------------------------------------------------------
# 5. Project Recommendations
# ---------------------------------------------------------------------------

def recommend_projects(career_goal: str, skills: list[str], difficulty_focus: str = "All") -> dict[str, Any]:
    canonical_career, info = get_career_entry(career_goal)

    prompt = f"""
Recommend 6 practical portfolio projects for a college student aiming to become a {career_goal or canonical_career}.
Current skills: {', '.join(skills) or 'Beginner basics'}
Difficulty preference: {difficulty_focus} (if All, include 2 Beginner, 2 Intermediate, and 2 Advanced projects).

Return strictly valid JSON:
{{
  "projects": [
    {{
      "title": "string",
      "problem_statement": "string",
      "description": "string",
      "technologies": ["string"],
      "difficulty": "Beginner|Intermediate|Advanced",
      "expected_outcome": "string",
      "skills_gained": ["string"]
    }}
  ]
}}
"""
    live, parsed, notice = _call_gemini(prompt, expect_json=True)
    if live and isinstance(parsed, dict) and isinstance(parsed.get("projects"), list) and parsed["projects"]:
        projects = []
        for p in parsed["projects"][:6]:
            diff = p.get("difficulty", "Intermediate")
            if diff not in ("Beginner", "Intermediate", "Advanced"):
                diff = "Intermediate"
            projects.append({
                "title": str(p.get("title", "Portfolio Project"))[:200],
                "problem_statement": str(p.get("problem_statement", "")),
                "description": str(p.get("description", "")),
                "technologies": [str(x) for x in p.get("technologies", [])[:8]],
                "difficulty": diff,
                "expected_outcome": str(p.get("expected_outcome", "")),
                "skills_gained": [str(x) for x in p.get("skills_gained", [])[:6]],
            })
        return {"projects": projects, "is_demo_mode": False, "notice": ""}

    tech_pool = info["tools_technologies"][:6]
    req_pool = info["required_skills"]
    base_titles = info["suggested_projects"]
    catalog_projects = [
        {
            "title": base_titles[0],
            "problem_statement": f"Students often lack a structured starter project that demonstrates core {canonical_career} fundamentals.",
            "description": f"Build a clean, well-documented implementation of '{base_titles[0]}' focusing on foundational workflows, error handling, and clean README docs.",
            "technologies": tech_pool[:3],
            "difficulty": "Beginner",
            "expected_outcome": "A deployable or runnable starter repo you can explain step-by-step in interviews.",
            "skills_gained": req_pool[:3],
        },
        {
            "title": f"{canonical_career} Mini-Toolkit & Tracker",
            "problem_statement": "Learners need repeatable utilities to practice daily concepts rather than passive tutorials.",
            "description": f"Create a modular CLI or web utility tailored for {canonical_career} tasks with input validation and automated checks.",
            "technologies": tech_pool[1:4] if len(tech_pool) >= 4 else tech_pool[:3],
            "difficulty": "Beginner",
            "expected_outcome": "Working tool with clean modular code and unit tests.",
            "skills_gained": req_pool[2:5] if len(req_pool) >= 5 else req_pool[:3],
        },
        {
            "title": base_titles[1],
            "problem_statement": "Campus teams struggle with manual workflows that can be automated cleanly.",
            "description": f"Develop '{base_titles[1]}' featuring real persistence, clear user roles or pipelines, and visual feedback.",
            "technologies": tech_pool[:5],
            "difficulty": "Intermediate",
            "expected_outcome": "Portfolio-ready intermediate application showing real problem solving.",
            "skills_gained": req_pool[3:7] if len(req_pool) >= 7 else req_pool[:4],
        },
        {
            "title": f"Automated Quality & Insights Pipeline ({canonical_career})",
            "problem_statement": "Most student projects stop at happy-path demos without monitoring, testing, or evaluation.",
            "description": f"Design an intermediate workflow integrating testing, validation, and metrics reporting tailored to {canonical_career}.",
            "technologies": tech_pool[2:6] if len(tech_pool) >= 6 else tech_pool[:4],
            "difficulty": "Intermediate",
            "expected_outcome": "Repeatable pipeline with documented trade-offs and benchmarks.",
            "skills_gained": req_pool[4:8] if len(req_pool) >= 8 else req_pool[:4],
        },
        {
            "title": base_titles[2],
            "problem_statement": "Entry-level candidates stand out by shipping scalable, end-to-end systems handling real edge cases.",
            "description": f"Architect and ship '{base_titles[2]}' end-to-end with security best practices, observability, and clear architecture notes.",
            "technologies": tech_pool[:6],
            "difficulty": "Advanced",
            "expected_outcome": "Flagship capstone project demonstrating production-minded engineering.",
            "skills_gained": req_pool[-4:],
        },
        {
            "title": f"Scalable Capstone: Real-World {canonical_career} Platform",
            "problem_statement": "Real teams require maintainable architecture, documentation, and measurable reliability.",
            "description": f"Combine everything in your roadmap into a multi-user or multi-module {canonical_career} system with thorough evaluation and live demo.",
            "technologies": info["tools_technologies"][:6],
            "difficulty": "Advanced",
            "expected_outcome": "Comprehensive capstone with architecture diagram, tests, and demo walkthrough.",
            "skills_gained": req_pool[-5:],
        },
    ]

    if difficulty_focus != "All":
        filtered = [p for p in catalog_projects if p["difficulty"] == difficulty_focus]
        catalog_projects = filtered or catalog_projects[:3]

    return {"projects": catalog_projects, "is_demo_mode": True, "notice": notice}


# ---------------------------------------------------------------------------
# 6. Mock Interviews
# ---------------------------------------------------------------------------

def generate_interview_questions(career_role: str, category: str, difficulty: str, count: int = 4) -> dict[str, Any]:
    prompt = f"""
Generate {count} realistic {difficulty}-level {category} mock interview questions for a college student applying as a {career_role}.
Return strictly valid JSON:
{{
  "questions": [
    {{"question": "string", "question_type": "{category}"}}
  ]
}}
"""
    live, parsed, notice = _call_gemini(prompt, expect_json=True)
    if live and isinstance(parsed, dict) and isinstance(parsed.get("questions"), list) and parsed["questions"]:
        qs = [
            {"question": str(q.get("question", "")), "question_type": str(q.get("question_type", category))}
            for q in parsed["questions"][:count]
            if q.get("question")
        ]
        if qs:
            return {"questions": qs, "is_demo_mode": False, "notice": ""}

    banks = {
        "Technical": [
            f"What are the core building blocks and trade-offs you consider when designing a solution as a {career_role}?",
            f"Walk me through a technical bug or challenge you faced in a {career_role}-related project and how you resolved it.",
            f"How would you ensure reliability, security, and maintainability in a project targeting {career_role}?",
            f"Explain how testing and performance debugging fit into your workflow as a {career_role}.",
            f"If you had to scale a student project to 10,000 active users, what would break first and why?",
        ],
        "HR": [
            "Tell me about yourself, your academic background, and why this career path excites you.",
            "Describe a team project where you faced disagreement or tight deadlines. How did you handle it?",
            "What is one technical weakness you are actively working to improve right now?",
            "Where do you see yourself growing over the next 2 years after graduation?",
            "Give an example of a time you learned a completely new tool quickly.",
        ],
        "Programming": [
            "Explain the difference between time complexity and space complexity with a real example you coded.",
            "Given a list of numbers, how would you find duplicate elements efficiently? Compare two approaches.",
            "How do hash maps work under the hood, and when should you choose them over arrays or lists?",
            "What is recursion, and when might an iterative solution be safer than a recursive one?",
            "Walk through how you validate inputs and handle exceptions cleanly in your preferred language.",
        ],
        "Aptitude": [
            "A train travels 120 km in 2 hours and returns at 40 km/h. What is its average speed for the entire round trip?",
            "If 5 developers finish a module in 12 days, how many days will 6 developers take at the same pace?",
            "A dataset grows by 20% in month one and drops by 20% in month two. Is it back to the original size? Explain.",
            "Three tasks depend on each other sequentially (2 hrs, 3 hrs, 1 hr) and one independent task takes 4 hrs. What is the minimum total time if 2 people work?",
            "You have 8 identical-looking coins and 1 is heavier. What is the minimum number of balance weighings needed to find it?",
        ],
    }
    selected = banks.get(category, banks["Technical"])[:count]
    return {
        "questions": [{"question": q, "question_type": category} for q in selected],
        "is_demo_mode": True,
        "notice": notice,
    }


def evaluate_interview_answer(career_role: str, question: str, category: str, user_answer: str) -> dict[str, Any]:
    prompt = f"""
Evaluate this college student's mock interview answer fairly, constructively, and accurately.
Role: {career_role}
Category: {category}
Question: {question}
Student Answer:
\"\"\"
{user_answer[:4000]}
\"\"\"

Return strictly valid JSON:
{{
  "score": 0,
  "feedback": "Concise overall evaluation",
  "strengths": ["string"],
  "weaknesses": ["string"],
  "improvements": ["string"],
  "sample_answer": "A clear, strong sample answer tailored to a student/fresher"
}}
"""
    live, parsed, notice = _call_gemini(prompt, expect_json=True)
    if live and isinstance(parsed, dict):
        return {
            "score": round(max(0.0, min(100.0, float(parsed.get("score", 60)))), 1),
            "feedback": str(parsed.get("feedback", "")),
            "strengths": [str(x) for x in parsed.get("strengths", [])[:4]],
            "weaknesses": [str(x) for x in parsed.get("weaknesses", [])[:4]],
            "improvements": [str(x) for x in parsed.get("improvements", [])[:4]],
            "sample_answer": str(parsed.get("sample_answer", "")),
            "is_demo_mode": False,
            "notice": "",
        }

    words = user_answer.strip().split()
    length = len(words)
    lower = user_answer.lower()
    has_example = any(k in lower for k in ("example", "project", "built", "because", "for instance", "result", "used", "complexity", "o("))
    has_structure = any(k in lower for k in ("first", "second", "then", "finally", "however", "therefore", "step"))

    score = 45.0
    if length >= 20:
        score += 12
    if length >= 45:
        score += 12
    if length >= 80:
        score += 8
    if has_example:
        score += 13
    if has_structure:
        score += 10
    score = min(92.0, score)

    strengths = []
    weaknesses = []
    improvements = []
    if length >= 25:
        strengths.append("Provided a substantive explanation instead of a one-line reply.")
    else:
        weaknesses.append("Answer is brief and lacks supporting depth.")
    if has_example:
        strengths.append("Referenced reasoning or concrete examples to support the response.")
    else:
        weaknesses.append("Missing a specific example, formula, or trade-off.")
        improvements.append("Add one concrete example from a college project, lab, or code snippet.")
    if has_structure:
        strengths.append("Good logical sequencing using clear transition cues.")
    else:
        improvements.append("Structure your reply as: Context → Approach → Outcome (or Definition → Example → Trade-off).")

    if not strengths:
        strengths.append("Attempted the question directly and clearly.")
    if not weaknesses:
        weaknesses.append("Could include sharper metrics or edge-case awareness.")
    if not improvements:
        improvements.append("Practice delivering this answer concisely within 60–90 seconds.")

    sample = (
        f"A strong {category.lower()} answer starts by clearly stating the core concept or context in one sentence, "
        f"explains your step-by-step reasoning or trade-offs relevant to {career_role}, includes one concrete project "
        f"example (or calculation for aptitude), and concludes with the outcome or lesson learned."
    )
    return {
        "score": round(score, 1),
        "feedback": f"Solid baseline attempt ({length} words). Focus on sharper structure and concrete examples to stand out in real interviews.",
        "strengths": strengths,
        "weaknesses": weaknesses,
        "improvements": improvements,
        "sample_answer": sample,
        "is_demo_mode": True,
        "notice": notice,
    }


# ---------------------------------------------------------------------------
# 7. AI Career Mentor Chatbot (English & Tamil)
# ---------------------------------------------------------------------------

def chat_with_mentor(
    message: str,
    language_pref: str,
    profile_data: dict[str, Any],
    history: list[dict[str, str]],
) -> dict[str, Any]:
    detected_lang = "ta" if (language_pref == "ta" or (language_pref == "auto" and is_tamil_text(message))) else "en"

    history_text = "\n".join(f"{h['role'].upper()}: {h['content']}" for h in history[-8:])
    system_prompt = (
        "You are SkillPath AI Mentor, a warm, beginner-friendly, practical career mentor for college students. "
        "Help with career selection, programming languages, learning resources, placements, resumes, interviews, and projects. "
        "Never guarantee jobs or salaries. Never invent student qualifications. "
        + (
            "Respond clearly in natural, easy-to-understand Tamil (you may keep technical keywords like Python, React, SQL, Resume, GitHub in English)."
            if detected_lang == "ta"
            else "Respond clearly in friendly, actionable English with short bullet points when helpful."
        )
    )
    prompt = f"""
Student Context:
- Target Career: {profile_data.get('preferred_career') or 'Exploring'}
- Knowledge Level: {profile_data.get('knowledge_level') or 'Beginner'}
- Current Skills: {', '.join(profile_data.get('technical_skills', []) + profile_data.get('programming_languages', [])) or 'Not specified'}
- Department/Year: {profile_data.get('department') or ''} {profile_data.get('academic_year') or ''}

Recent Conversation:
{history_text or 'None'}

Student Question:
{message}
"""
    live, text, notice = _call_gemini(prompt, system_instruction=system_prompt, expect_json=False)
    if live and text:
        return {"reply": text, "language": detected_lang, "is_demo_mode": False, "notice": ""}

    # Helpful bilingual Demo Mode reply
    target = profile_data.get("preferred_career") or "Full Stack Developer"
    low = message.lower()

    if detected_lang == "ta":
        if any(w in low for w in ("resume", "ரெஸ்யூமே", "சுயவிவர")):
            reply = (
                f"**[Demo Mode]** உங்கள் Resume-ஐ மேம்படுத்த சில எளிய குறிப்புகள்:\n"
                f"• தெளிவான Education, Technical Skills, Projects, Internships பிரிவுகளை சேர்க்கவும்.\n"
                f"• {target} பணிக்கு பொருத்தமான உண்மையான skills மற்றும் mini-projects-ஐ மட்டும் குறிப்பிடவும்.\n"
                f"• SkillPath AI-இன் **Resume Analyzer** பக்கத்தில் உங்கள் PDF-ஐ பதிவேற்றி score மற்றும் Job Description match-ஐ பார்க்கலாம்."
            )
        elif any(w in low for w in ("interview", "நேர்காணல்", "placement")):
            reply = (
                f"**[Demo Mode]** {target} Placement & Interview தயாரிப்பு திட்டம்:\n"
                f"• தினமும் 1–2 Programming / DSA கேள்விகளை பயிற்சி செய்யவும்.\n"
                f"• உங்கள் 2 முக்கிய Projects-ஐ *Problem → Tech Stack → Result* வடிவில் விளக்கப் பழகவும்.\n"
                f"• நமது **Mock Interview** பிரிவில் Technical, HR, Aptitude பயிற்சி செய்து feedback பெறலாம்."
            )
        else:
            reply = (
                f"**[Demo Mode]** வணக்கம்! **{target}** இலக்கிற்கான எளிய வழிகாட்டுதல்:\n"
                f"• முதலில் **Roadmap** பகுதியில் உள்ள அடுத்த topic-ஐ தினமும் 1–2 மணி நேரம் படியுங்கள்.\n"
                f"• வெறும் வீடியோ பார்ப்பதற்கு பதிலாக சிறிய mini-project செய்து GitHub-ல் சேமிக்கவும்.\n"
                f"• **Skill Gap Analysis** மூலம் விடுபட்ட முக்கிய skills-ஐ கண்டறிந்து பயிற்சி செய்யுங்கள்.\n"
                f"*(நேரடி Gemini AI பதில்களுக்கு `GEMINI_API_KEY`-ஐ backend `.env`-ல் சேர்க்கவும்.)*"
            )
        return {"reply": reply, "language": "ta", "is_demo_mode": True, "notice": notice}

    if "resume" in low or "cv" in low:
        reply = (
            f"**[Demo Mode]** Practical tips to sharpen your resume for **{target}**:\n"
            f"- Keep it to 1 clean page with Contact, Education, Skills, Projects, and Experience/Achievements.\n"
            f"- Only list skills and projects you have genuinely built or practiced—be ready to discuss every bullet.\n"
            f"- Use the **Resume Analyzer** tab to upload your PDF and compare it against a real job description."
        )
    elif "interview" in low or "placement" in low:
        reply = (
            f"**[Demo Mode]** Actionable interview prep checklist for **{target}**:\n"
            f"- Practice 2 core concepts and 1 coding/logic problem daily.\n"
            f"- Prepare a 60-second walkthrough of your best project (*Problem → Architecture → Challenge → Outcome*).\n"
            f"- Run a session in **Mock Interviews** covering Technical, HR, Programming, and Aptitude rounds."
        )
    elif "project" in low:
        reply = (
            f"**[Demo Mode]** To pick a standout **{target}** project:\n"
            f"- Solve a real campus or personal problem instead of copying a generic todo app.\n"
            f"- Include a clear README, screenshots, validation, and error handling.\n"
            f"- Check the **Projects** tab for beginner, intermediate, and advanced ideas matched to your profile."
        )
    else:
        reply = (
            f"**[Demo Mode]** Here is a clear next step for your **{target}** journey:\n"
            f"- Focus on 1 topic at a time from your **Learning Roadmap** and mark it complete only after building a small exercise.\n"
            f"- Review **Skill Gap Analysis** weekly so you spend time on high-priority missing skills.\n"
            f"- Stay consistent with **Daily Tasks**—small 45-minute sessions beat cramming.\n"
            f"*(Tip: Add `GEMINI_API_KEY` in `backend/.env` to enable live Gemini AI mentoring in English & Tamil.)*"
        )
    return {"reply": reply, "language": "en", "is_demo_mode": True, "notice": notice}


# ---------------------------------------------------------------------------
# 8. Daily Learning Tasks
# ---------------------------------------------------------------------------

def generate_daily_tasks(
    career_goal: str,
    pending_topics: list[str],
    missing_skills: list[str],
    count: int = 4,
    focus_area: str = "",
) -> dict[str, Any]:
    prompt = f"""
Create {count} realistic, bite-sized daily learning tasks for a college student targeting "{career_goal}".
Pending roadmap topics: {', '.join(pending_topics[:5]) or 'General fundamentals'}
Priority missing skills: {', '.join(missing_skills[:5]) or 'Core practice'}
Optional focus area: {focus_area or 'Balanced learning and practice'}

Return strictly valid JSON:
{{
  "tasks": [
    {{
      "title": "string (concise action)",
      "description": "string",
      "category": "Learning|Practice|Project|Interview|Resume",
      "estimated_minutes": 30
    }}
  ]
}}
"""
    live, parsed, notice = _call_gemini(prompt, expect_json=True)
    if live and isinstance(parsed, dict) and isinstance(parsed.get("tasks"), list) and parsed["tasks"]:
        tasks = []
        valid_cats = ("Learning", "Practice", "Project", "Interview", "Resume")
        for t in parsed["tasks"][:count]:
            cat = t.get("category", "Learning")
            if cat not in valid_cats:
                cat = "Learning"
            tasks.append({
                "title": str(t.get("title", "Study core concept"))[:220],
                "description": str(t.get("description", "")),
                "category": cat,
                "estimated_minutes": max(10, min(240, int(t.get("estimated_minutes", 30)))),
            })
        return {"tasks": tasks, "is_demo_mode": False, "notice": ""}

    next_topic = pending_topics[0] if pending_topics else f"{career_goal} Fundamentals"
    gap_skill = missing_skills[0] if missing_skills else f"{career_goal} core tooling"
    templates = [
        {
            "title": f"Study: {next_topic}",
            "description": f"Read core docs/notes and write 5 summary bullet points on {next_topic}.",
            "category": "Learning",
            "estimated_minutes": 40,
        },
        {
            "title": f"Hands-on drill: {gap_skill}",
            "description": f"Complete one focused practical exercise using {gap_skill} without copying solutions.",
            "category": "Practice",
            "estimated_minutes": 35,
        },
        {
            "title": f"Progress your {career_goal} mini-project",
            "description": "Ship one small feature, fix a bug, or improve error handling and commit to Git.",
            "category": "Project",
            "estimated_minutes": 45,
        },
        {
            "title": "Practice 1 mock interview question",
            "description": "Answer a Technical or HR question aloud and record areas to sharpen.",
            "category": "Interview",
            "estimated_minutes": 20,
        },
        {
            "title": "Refine one resume bullet point",
            "description": "Polish an authentic project description to clearly state problem, tools, and outcome.",
            "category": "Resume",
            "estimated_minutes": 20,
        },
    ]
    if focus_area:
        templates[0]["title"] = f"Focus session: {focus_area}"
        templates[0]["description"] = f"Dedicate focused time to understanding and practicing {focus_area}."

    return {"tasks": templates[:count], "is_demo_mode": True, "notice": notice}
