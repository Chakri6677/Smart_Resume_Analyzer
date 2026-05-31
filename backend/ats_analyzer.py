"""
Smart Resume AI — ML-Based ATS Analyzer v3
Uses semantic matching + TF-IDF + skill graph instead of naive keyword lookup.
All skills/roles come from the structured dataset (data science project style).
"""

import re
import math
import datetime
from typing import Dict, List, Tuple, Set
from collections import defaultdict

# ── Import structured dataset ────────────────────────────────────────────────
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from data.skills_dataset import (
    SKILLS_TAXONOMY, ALIAS_TO_SKILL, ROLE_PROFILES_DATASET,
    SEMANTIC_GROUPS, SEMANTIC_MAP, POWER_VERBS_DATASET,
    WEAK_VERBS_DATASET, CERTIFICATIONS_DATASET, INDUSTRY_TIPS_DATASET,
)

# ── Optional ML libraries ────────────────────────────────────────────────────
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity as _sk_cosine
    SKLEARN_OK = True
except ImportError:
    SKLEARN_OK = False

try:
    import nltk
    nltk.download("stopwords", quiet=True)
    nltk.download("punkt", quiet=True)
    from nltk.corpus import stopwords
    from nltk.stem import PorterStemmer
    STOP_WORDS = set(stopwords.words("english"))
    _stemmer = PorterStemmer()
    NLTK_OK = True
except Exception:
    STOP_WORDS = {"the","a","an","is","are","was","were","be","been","have",
                  "has","had","do","does","did","to","of","in","for","on",
                  "with","at","by","from","as","and","or","not","this","that"}
    _stemmer = None
    NLTK_OK = False

# Build role skills alias for backward compatibility
ROLE_SKILLS = {
    role: [s for tier in data["required_skills"].values() for s in tier]
    for role, data in ROLE_PROFILES_DATASET.items()
}


# ═══════════════════════════════════════════════════════════════════════════════
# ML SKILL EXTRACTOR — Dataset-driven, not hardcoded list
# ═══════════════════════════════════════════════════════════════════════════════

def _normalize_text(text: str) -> str:
    """Lowercase, remove punctuation noise but preserve meaningful chars."""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _extract_ngrams(text: str, n: int = 2) -> List[str]:
    """Extract n-grams for multi-word skill detection."""
    words = text.split()
    return [" ".join(words[i:i+n]) for i in range(len(words) - n + 1)]


def extract_skills_ml(text: str) -> Dict[str, float]:
    """
    ML-style skill extractor: scans text against full taxonomy,
    including aliases and multi-word phrases. Returns skill -> confidence.
    """
    text_norm = _normalize_text(text)
    detected = {}

    # Phase 1: Direct alias match (exact phrase in text)
    for alias, canonical in ALIAS_TO_SKILL.items():
        pattern = r"\b" + re.escape(alias) + r"\b"
        if re.search(pattern, text_norm):
            meta = SKILLS_TAXONOMY.get(canonical, {})
            weight = meta.get("weight", 0.7)
            # Use max confidence if multiple aliases match same skill
            if canonical not in detected or detected[canonical] < weight:
                detected[canonical] = weight

    # Phase 2: Semantic group expansion (if you have skill A, partial credit for group)
    expanded = {}
    for skill, conf in detected.items():
        expanded[skill] = conf
        if skill in SEMANTIC_MAP:
            group = SEMANTIC_MAP[skill]
            for related in group:
                if related in ALIAS_TO_SKILL:
                    canonical = ALIAS_TO_SKILL[related]
                    if canonical not in expanded:
                        expanded[canonical] = conf * 0.4  # partial semantic credit

    return expanded


def _tfidf_similarity(text_a: str, text_b: str) -> float:
    """TF-IDF cosine similarity between two documents."""
    if not SKLEARN_OK or not text_a.strip() or not text_b.strip():
        return _manual_cosine(text_a, text_b)
    try:
        vec = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 3),
            sublinear_tf=True,
            min_df=1,
        )
        matrix = vec.fit_transform([text_a, text_b])
        return float(_sk_cosine(matrix[0], matrix[1])[0][0])
    except Exception:
        return _manual_cosine(text_a, text_b)


def _manual_cosine(text_a: str, text_b: str) -> float:
    """Manual TF-IDF cosine fallback."""
    def tf(text):
        words = re.findall(r"\b\w+\b", text.lower())
        freq = defaultdict(int)
        for w in words:
            if w not in STOP_WORDS and len(w) > 2:
                freq[w] += 1
        total = max(sum(freq.values()), 1)
        return {k: v / total for k, v in freq.items()}

    tf_a = tf(text_a)
    tf_b = tf(text_b)
    vocab = set(tf_a) | set(tf_b)
    dot = sum(tf_a.get(w, 0) * tf_b.get(w, 0) for w in vocab)
    mag_a = math.sqrt(sum(v**2 for v in tf_a.values())) or 1
    mag_b = math.sqrt(sum(v**2 for v in tf_b.values())) or 1
    return dot / (mag_a * mag_b)


# ═══════════════════════════════════════════════════════════════════════════════
# EXPERIENCE DETECTION
# ═══════════════════════════════════════════════════════════════════════════════

def _years_from_text(text: str) -> float:
    text_lower = text.lower()
    total = 0.0

    for match in re.findall(r"(\d+(?:\.\d+)?)\+?\s*years?", text_lower):
        total = max(total, float(match))

    current_year = datetime.datetime.now().year
    range_years = 0
    for match in re.findall(r"(\d{4})\s*[-–—]\s*(present|current|now|(\d{4}))", text_lower):
        start = int(match[0])
        end = current_year if match[1] in ("present", "current", "now") else int(match[2] or current_year)
        diff = max(0, end - start)
        if 0 < diff <= 25:
            range_years += diff

    if range_years > 0:
        total = max(total, round(range_years * 0.85, 1))

    return round(total, 1)


# ═══════════════════════════════════════════════════════════════════════════════
# ATS FORMAT SCORE
# ═══════════════════════════════════════════════════════════════════════════════

def calculate_ats_score(resume_text: str, parsed: Dict) -> Dict:
    score = 100
    issues = []
    passed = []

    words = len(resume_text.split())
    if words < 150:
        score -= 20
        issues.append(f"Too short ({words} words). Aim for 300-700.")
    elif words > 900:
        score -= 8
        issues.append(f"Very long ({words} words). Consider trimming to under 800.")
    else:
        passed.append(f"Good word count ({words} words)")

    # Special chars
    if re.search(r"[★☆✗→←✓▪▸◦●■□▶]", resume_text):
        score -= 5
        issues.append("Special/unicode bullet characters found — use plain text bullets")

    # Contact info
    contact = parsed.get("contact", {})
    if contact.get("email"):
        passed.append("Email address found")
    else:
        score -= 12
        issues.append("Email address missing from resume")

    if contact.get("phone"):
        passed.append("Phone number found")
    else:
        score -= 8
        issues.append("Phone number missing")

    if contact.get("linkedin"):
        passed.append("LinkedIn profile found")
    else:
        score -= 3
        issues.append("LinkedIn URL not found (recommended)")

    # Section detection
    sections = parsed.get("sections", {})
    important_sections = ["experience", "education", "skills"]
    missing_sections = [s for s in important_sections if s not in sections or not sections[s]]
    if not missing_sections:
        passed.append("All key sections present (Experience, Education, Skills)")
    else:
        score -= len(missing_sections) * 5
        for s in missing_sections:
            issues.append(f"Section '{s.title()}' missing or empty")

    # Date format consistency
    date_patterns = re.findall(r"\d{4}\s*[-–]\s*(present|\d{4})", resume_text, re.I)
    if date_patterns:
        passed.append("Work dates detected with year ranges")
    else:
        score -= 3
        issues.append("No clear date ranges found — add 'Month Year – Month Year' format")

    # Tables / columns (common ATS failure)
    if resume_text.count("\t") > 10:
        score -= 5
        issues.append("Possible table formatting detected — ATS may misread columns")

    # Quantified achievements
    num_matches = re.findall(r"\d+\s*(%|percent|x|times|million|billion|\$|k\b)", resume_text, re.I)
    if len(num_matches) >= 3:
        passed.append(f"Quantified achievements found ({len(num_matches)} metrics)")
    elif len(num_matches) > 0:
        issues.append("Add more quantified achievements (numbers, %, $, x)")
    else:
        score -= 5
        issues.append("No quantified achievements found — add metrics and numbers")

    return {
        "ats_score": max(0, min(score, 100)),
        "issues": issues,
        "passed": passed,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# SEMANTIC KEYWORD ANALYSIS — ML-Based
# ═══════════════════════════════════════════════════════════════════════════════

def keyword_gap_analysis(resume_text: str, job_description: str) -> Dict:
    """
    Advanced semantic keyword analysis:
    1. TF-IDF cosine similarity on full documents
    2. Skill-taxonomy-aware matching (not just raw words)
    3. Semantic group expansion (if JD mentions 'cloud' we look for aws/gcp/azure)
    4. Phrase-level matching (2-3 word phrases)
    """
    if not job_description.strip():
        # No JD — estimate based on resume quality alone
        resume_skills = extract_skills_ml(resume_text)
        n_skills = len(resume_skills)
        base_score = min(60 + n_skills * 2, 80)
        return {
            "keyword_score": base_score,
            "found": list(resume_skills.keys())[:20],
            "missing": [],
            "found_count": n_skills,
            "missing_count": 0,
            "match_rate": base_score,
            "tfidf_similarity": 0.0,
            "semantic_boost": 0.0,
            "no_jd": True,
        }

    # Step 1: TF-IDF full-document similarity
    tfidf_sim = _tfidf_similarity(resume_text, job_description)

    # Step 2: Extract skills from JD and resume using ML extractor
    jd_skills = extract_skills_ml(job_description)
    resume_skills = extract_skills_ml(resume_text)

    # Step 3: Semantic keyword overlap (raw token level with stemming)
    def get_tokens(text):
        words = re.findall(r"\b[a-zA-Z][a-zA-Z+#.\-]{1,}\b", text.lower())
        return {w for w in words if w not in STOP_WORDS and len(w) > 2}

    jd_tokens = get_tokens(job_description)
    resume_tokens = get_tokens(resume_text)

    # Phase 1 matched: exact token overlap
    exact_found = jd_tokens & resume_tokens
    exact_missing = jd_tokens - resume_tokens
    exact_rate = len(exact_found) / max(len(jd_tokens), 1)

    # Step 4: Skill-level match rate (weighted by taxonomy)
    skill_match_score = 0.0
    total_weight = 0.0
    matched_skills = []
    missing_skills = []

    for skill, jd_conf in jd_skills.items():
        meta = SKILLS_TAXONOMY.get(skill, {})
        weight = meta.get("weight", 0.7)
        total_weight += weight * jd_conf

        if skill in resume_skills:
            skill_match_score += weight * jd_conf * min(resume_skills[skill], 1.0)
            matched_skills.append(skill)
        else:
            # Check semantic expansion: partial credit if related skill is in resume
            semantic_credit = 0.0
            if skill in SEMANTIC_MAP:
                for related in SEMANTIC_MAP[skill]:
                    if related in ALIAS_TO_SKILL:
                        canonical_related = ALIAS_TO_SKILL[related]
                        if canonical_related in resume_skills:
                            semantic_credit = 0.5  # partial match
                            break
            if semantic_credit > 0:
                skill_match_score += weight * jd_conf * semantic_credit
                matched_skills.append(f"{skill}*")  # mark as semantic match
            else:
                missing_skills.append(skill)

    skill_rate = skill_match_score / max(total_weight, 0.1)

    # Step 5: Composite score
    # Weights: TF-IDF 30%, exact token 25%, ML skill match 45%
    composite = (tfidf_sim * 0.30) + (exact_rate * 0.25) + (skill_rate * 0.45)

    # Calibration: scale to 0-100 and apply realistic bounds
    # A 70% composite maps to ~75% displayed score (reduces false lows)
    keyword_score = min(round(composite * 130, 1), 100)

    # Missing tokens — filter to meaningful ones
    filtered_missing = [
        t for t in sorted(exact_missing, key=lambda x: -len(x))
        if len(t) > 3 and t not in STOP_WORDS
    ][:15]

    return {
        "keyword_score": keyword_score,
        "found": sorted(set(matched_skills))[:20],
        "missing": filtered_missing,
        "found_count": len(matched_skills),
        "missing_count": len(missing_skills),
        "match_rate": round(exact_rate * 100, 1),
        "tfidf_similarity": round(tfidf_sim * 100, 1),
        "skill_match_rate": round(skill_rate * 100, 1),
        "semantic_boost": round((skill_rate - exact_rate) * 100, 1),
        "no_jd": False,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# SKILLS GAP ANALYSIS — Dataset-driven with semantic matching
# ═══════════════════════════════════════════════════════════════════════════════

def skills_gap_breakdown(resume_text: str, target_role: str) -> Dict:
    """
    ML-enhanced skill gap analysis:
    - Uses ROLE_PROFILES_DATASET as the ground truth
    - Semantic matching: 'numpy' counts toward 'data analysis'
    - Confidence-weighted scoring
    """
    profile = ROLE_PROFILES_DATASET.get(target_role, {})
    if not profile:
        # Fallback: detect skills generically
        detected = extract_skills_ml(resume_text)
        return {
            "target_role": target_role,
            "skills_score": min(50 + len(detected) * 2, 80),
            "tier_breakdown": {},
            "present": list(detected.keys()),
            "priority_missing": [],
            "coverage": f"{len(detected)}/unknown",
            "role_skills": [],
        }

    skill_map = profile.get("required_skills", {})
    resume_skills = extract_skills_ml(resume_text)  # ML skill extractor
    text_lower = resume_text.lower()

    results = {}
    all_present = []
    all_missing = []
    weighted_score = 0.0

    tier_weights = {"critical": 0.50, "important": 0.35, "nice": 0.15}

    for tier, skills in skill_map.items():
        present = []
        missing = []

        for skill in skills:
            # Check 1: ML extractor found this skill
            if skill in resume_skills:
                present.append(skill)
                continue

            # Check 2: Alias match in raw text
            found_via_alias = False
            for alias, canonical in ALIAS_TO_SKILL.items():
                if canonical == skill and re.search(r"\b" + re.escape(alias) + r"\b", text_lower):
                    present.append(skill)
                    found_via_alias = True
                    break
            if found_via_alias:
                continue

            # Check 3: Semantic group — if a related skill is present, partial credit
            if skill in SEMANTIC_MAP:
                group_skills = SEMANTIC_MAP[skill]
                group_hit = any(
                    ALIAS_TO_SKILL.get(related, "") in resume_skills
                    for related in group_skills
                )
                if group_hit:
                    present.append(f"{skill}~")  # semantic match marker
                    continue

            missing.append(skill)

        # Clean markers for display
        present_clean = [s.rstrip("~") for s in present]
        tier_score = round(len(present_clean) / max(len(skills), 1) * 100, 1)
        weighted_score += tier_score * tier_weights.get(tier, 0)

        all_present.extend(present_clean)
        all_missing.extend([(s, tier) for s in missing])

        results[tier] = {
            "present": present_clean,
            "missing": missing,
            "score": tier_score,
        }

    priority_missing = [{"skill": s, "priority": tier} for s, tier in all_missing]
    total_skills = sum(len(v) for v in skill_map.values())
    coverage = f"{len(all_present)}/{total_skills}"

    # Semantic keywords bonus — role's semantic context found in resume
    semantic_kws = profile.get("semantic_keywords", [])
    semantic_hits = sum(1 for kw in semantic_kws if kw.lower() in text_lower)
    semantic_bonus = min(semantic_hits / max(len(semantic_kws), 1) * 10, 10)

    final_score = min(round(weighted_score + semantic_bonus, 1), 100)

    return {
        "target_role": target_role,
        "skills_score": final_score,
        "tier_breakdown": results,
        "present": all_present,
        "priority_missing": priority_missing,
        "coverage": coverage,
        "role_skills": [s for tier_list in skill_map.values() for s in tier_list],
        "semantic_bonus": round(semantic_bonus, 1),
    }


# ═══════════════════════════════════════════════════════════════════════════════
# EXPERIENCE ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

def experience_analysis(resume_text: str, target_role: str) -> Dict:
    profile = ROLE_PROFILES_DATASET.get(target_role, {})
    detected = _years_from_text(resume_text)
    min_req = profile.get("min_experience", 0)
    max_req = profile.get("max_experience", 5)

    if detected == 0:
        score = 45
        status = "not_detected"
    elif detected < min_req:
        ratio = detected / max(min_req, 1)
        score = int(55 + ratio * 25)
        status = "below"
    elif detected <= max_req:
        score = 92
        status = "match"
    else:
        # Overqualified — still a good score
        score = 80
        status = "overqualified"

    # Quantification check
    bullets = re.findall(r"[•\-*]\s*.+", resume_text)
    quantified = [b for b in bullets if re.search(r"\d+\s*(%|\$|x\b|times|percent)", b, re.I)]
    quant_rate = round(len(quantified) / max(len(bullets), 1) * 100, 1)

    # Action verbs check
    all_power_verbs = [v.lower() for verbs in POWER_VERBS_DATASET.values() for v in verbs]
    strong_verbs = [v for v in all_power_verbs if v in resume_text.lower()]
    weak_found = [w for w in WEAK_VERBS_DATASET if w in resume_text.lower()]

    return {
        "experience_score": score,
        "years_detected": detected,
        "min_required": min_req,
        "max_required": max_req,
        "exp_status": status,
        "quantification": {
            "quantified": len(quantified),
            "total_bullets": len(bullets),
            "quant_rate": quant_rate,
        },
        "action_verbs": {
            "strong_verbs": strong_verbs[:10],
            "weak_phrases": weak_found[:5],
        },
    }


# ═══════════════════════════════════════════════════════════════════════════════
# NECESSITIES CHECK — Role requirements from dataset
# ═══════════════════════════════════════════════════════════════════════════════

def necessities_check(resume_text: str, target_role: str) -> Dict:
    profile = ROLE_PROFILES_DATASET.get(target_role, {})
    necessities = profile.get("required_necessities", [])
    preferred_certs = profile.get("preferred_certs", [])
    degree_keywords = profile.get("degree", [])
    text_lower = resume_text.lower()

    checks = []
    passed = 0

    for req in necessities:
        # Multi-term check: any of the words in the requirement appear
        req_words = req.lower().split()
        hit_count = sum(1 for w in req_words if w in text_lower)
        confidence = round(hit_count / len(req_words) * 100)
        found = confidence >= 50

        if found:
            passed += 1
        checks.append({
            "requirement": req,
            "status": "pass" if found else "fail",
            "confidence": confidence,
        })

    # Certification check
    matched_certs = [c for c in preferred_certs if c.lower() in text_lower]
    has_certs = len(matched_certs) > 0

    # Degree check
    has_degree = any(d in text_lower for d in degree_keywords)
    found_degree = next((d for d in degree_keywords if d in text_lower), "Not found")

    score = round(passed / max(len(necessities), 1) * 100, 1)

    # Certification bonus
    cert_bonus = min(len(matched_certs) * 5, 15)
    final_score = min(score + cert_bonus, 100)

    return {
        "necessities_score": final_score,
        "requirements": checks,
        "passed": passed,
        "total": len(necessities),
        "certifications": {
            "has_certifications": has_certs,
            "matched_preferred": matched_certs,
        },
        "degree": {
            "has_degree": has_degree,
            "degree_type": found_degree,
        },
    }


# ═══════════════════════════════════════════════════════════════════════════════
# SUGGESTIONS ENGINE — Context-aware
# ═══════════════════════════════════════════════════════════════════════════════

def generate_suggestions(result: Dict, target_role: str) -> Dict:
    critical = []
    high = []
    quick = []

    skills = result.get("skills_details", {})
    ats = result.get("ats_details", {})
    exp = result.get("experience_details", {})
    kw = result.get("keyword_details", {})

    profile = ROLE_PROFILES_DATASET.get(target_role, {})
    action_verbs_hint = profile.get("action_verbs", ["Led", "Built", "Designed"])

    # Critical — missing critical skills
    for item in skills.get("priority_missing", []):
        if item.get("priority") == "critical":
            skill = item.get("skill", "")
            critical.append({
                "type": "error",
                "area": "Skills",
                "title": f"Missing critical skill: {skill}",
                "desc": f"This skill is heavily weighted for {target_role} positions and flagged by ATS filters.",
                "example": f"Add '{skill}' to your skills section or describe it in project bullets.",
                "impact": "+8–12 ATS points",
            })

    # ATS Issues
    for issue in ats.get("issues", []):
        critical.append({
            "type": "warning",
            "area": "ATS Format",
            "title": issue,
            "desc": "ATS formatting issues reduce parse accuracy and lower your score.",
            "example": "Use standard section headers and plain text formatting.",
            "impact": "+3–7 ATS points",
        })

    # High priority — missing important skills
    for item in skills.get("priority_missing", []):
        if item.get("priority") == "important":
            skill = item.get("skill", "")
            high.append({
                "type": "warning",
                "area": "Skills",
                "title": f"Add important skill: {skill}",
                "desc": f"'{skill}' appears in most {target_role} job descriptions.",
                "example": f"Mention '{skill}' in a project where you used it.",
                "impact": "+3–6 ATS points",
            })

    # Quantification
    quant = exp.get("quantification", {})
    if quant.get("quant_rate", 100) < 40:
        high.append({
            "type": "warning",
            "area": "Content",
            "title": "Add quantified achievements",
            "desc": "Only " + str(quant.get("quantified", 0)) + " of your bullets contain metrics.",
            "example": f"'Reduced API latency by 40%' or 'Managed team of 5 engineers'",
            "impact": "+5–10 ATS points",
        })

    # Keyword suggestions
    missing_kws = kw.get("missing", [])
    if missing_kws:
        high.append({
            "type": "warning",
            "area": "Keywords",
            "title": "Add missing keywords from job description",
            "desc": f"These keywords appear in the JD but not in your resume: {', '.join(missing_kws[:5])}",
            "example": "Naturally weave keywords into bullet points and skill sections.",
            "impact": "+4–8 ATS points",
        })

    # Weak verbs
    weak = exp.get("action_verbs", {}).get("weak_phrases", [])
    if weak:
        high.append({
            "type": "warning",
            "area": "Language",
            "title": "Replace weak phrases with action verbs",
            "desc": f"Weak phrases found: {', '.join(weak[:3])}",
            "example": f"Replace with: {', '.join(action_verbs_hint[:3])}",
            "impact": "+2–5 ATS points",
        })

    # Quick wins
    if not result.get("ats_details", {}).get("passed", []):
        quick.append({
            "type": "tip",
            "area": "Format",
            "title": "Use standard section headings",
            "desc": "ATS systems look for standard headers: 'Experience', 'Education', 'Skills'.",
            "example": "Rename 'Work History' → 'Experience', 'Competencies' → 'Skills'",
            "impact": "+2–4 ATS points",
        })

    quick.append({
        "type": "tip",
        "area": "Format",
        "title": "Add LinkedIn URL to header",
        "desc": "LinkedIn profiles are checked by 87% of recruiters. Make it easy to find.",
        "example": "linkedin.com/in/yourname",
        "impact": "+2 ATS points",
    })

    quick.append({
        "type": "tip",
        "area": "Keywords",
        "title": "Mirror job description language",
        "desc": "Use the same phrasing the JD uses — 'REST APIs' not just 'APIs'.",
        "example": "If JD says 'cloud infrastructure', use that exact phrase.",
        "impact": "+3–5 ATS points",
    })

    for item in skills.get("priority_missing", []):
        if item.get("priority") == "nice":
            quick.append({
                "type": "tip",
                "area": "Skills",
                "title": f"Consider adding: {item.get('skill', '')}",
                "desc": "Nice-to-have skill that differentiates candidates.",
                "example": f"If you have any exposure to {item.get('skill','')}, mention it.",
                "impact": "+1–3 ATS points",
            })

    return {"critical": critical, "high": high[:6], "quick_wins": quick[:5]}


# ═══════════════════════════════════════════════════════════════════════════════
# FULL ANALYSIS — Composite ML score
# ═══════════════════════════════════════════════════════════════════════════════

def full_analysis(parsed: Dict, job_description: str, target_role: str) -> Dict:
    text = parsed.get("text", "")

    ats = calculate_ats_score(text, parsed)
    keywords = keyword_gap_analysis(text, job_description)
    skills = skills_gap_breakdown(text, target_role)
    exp = experience_analysis(text, target_role)
    nec = necessities_check(text, target_role)

    # Weighted composite score
    # Calibrated weights: keywords 30%, skills 30%, ats 20%, exp 12%, nec 8%
    overall = round(
        keywords.get("keyword_score", 0) * 0.30 +
        skills.get("skills_score", 0) * 0.30 +
        ats.get("ats_score", 0) * 0.20 +
        exp.get("experience_score", 0) * 0.12 +
        nec.get("necessities_score", 0) * 0.08,
        1,
    )

    # Assemble result dict
    result_details = {
        "skills_details": skills,
        "ats_details": ats,
        "experience_details": exp,
        "keyword_details": keywords,
    }
    feedback = generate_suggestions(result_details, target_role)

    return {
        "overall_score": overall,
        "ats_score": ats.get("ats_score", 0),
        "keyword_score": keywords.get("keyword_score", 0),
        "skills_score": skills.get("skills_score", 0),
        "experience_score": exp.get("experience_score", 0),
        "necessities_score": nec.get("necessities_score", 0),
        "ats_details": ats,
        "keyword_details": keywords,
        "skills_details": skills,
        "experience_details": exp,
        "necessities_details": nec,
        "target_role": target_role,
        "feedback": feedback,
        "suggestions": feedback,
    }
