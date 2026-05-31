"""
Smart Resume AI — Skills & Roles Dataset
Data Science Project: All skills/roles stored as structured datasets.
Used by ML model instead of hardcoded keyword search.
"""

# ═══════════════════════════════════════════════════════════════════════════════
# CORE SKILLS TAXONOMY — Structured as dataset entries
# ═══════════════════════════════════════════════════════════════════════════════

SKILLS_TAXONOMY = {
    # ── Programming Languages ───────────────────────────────────────────────
    "python":          {"category": "programming", "weight": 1.0, "aliases": ["py", "python3"]},
    "java":            {"category": "programming", "weight": 0.9, "aliases": ["java8", "java11", "java17"]},
    "javascript":      {"category": "programming", "weight": 0.9, "aliases": ["js", "es6", "es2020", "ecmascript"]},
    "typescript":      {"category": "programming", "weight": 0.85, "aliases": ["ts"]},
    "c++":             {"category": "programming", "weight": 0.85, "aliases": ["cpp", "c plus plus"]},
    "c#":              {"category": "programming", "weight": 0.8, "aliases": ["csharp", "dotnet", ".net"]},
    "go":              {"category": "programming", "weight": 0.8, "aliases": ["golang"]},
    "rust":            {"category": "programming", "weight": 0.75, "aliases": []},
    "ruby":            {"category": "programming", "weight": 0.7, "aliases": ["ruby on rails", "rails"]},
    "php":             {"category": "programming", "weight": 0.7, "aliases": ["laravel", "symfony"]},
    "swift":           {"category": "programming", "weight": 0.75, "aliases": []},
    "kotlin":          {"category": "programming", "weight": 0.75, "aliases": []},
    "scala":           {"category": "programming", "weight": 0.7, "aliases": []},
    "r":               {"category": "programming", "weight": 0.8, "aliases": ["r programming", "rstudio"]},
    "matlab":          {"category": "programming", "weight": 0.6, "aliases": []},
    "bash":            {"category": "programming", "weight": 0.7, "aliases": ["shell", "shell scripting", "bash scripting"]},
    "powershell":      {"category": "programming", "weight": 0.6, "aliases": []},

    # ── Web Frameworks ──────────────────────────────────────────────────────
    "react":           {"category": "web_framework", "weight": 0.95, "aliases": ["reactjs", "react.js"]},
    "angular":         {"category": "web_framework", "weight": 0.85, "aliases": ["angularjs", "angular.js"]},
    "vue":             {"category": "web_framework", "weight": 0.8, "aliases": ["vuejs", "vue.js"]},
    "node.js":         {"category": "web_framework", "weight": 0.9, "aliases": ["nodejs", "node"]},
    "express":         {"category": "web_framework", "weight": 0.8, "aliases": ["expressjs", "express.js"]},
    "django":          {"category": "web_framework", "weight": 0.85, "aliases": []},
    "flask":           {"category": "web_framework", "weight": 0.8, "aliases": []},
    "fastapi":         {"category": "web_framework", "weight": 0.85, "aliases": []},
    "spring":          {"category": "web_framework", "weight": 0.85, "aliases": ["spring boot", "springboot"]},
    "next.js":         {"category": "web_framework", "weight": 0.85, "aliases": ["nextjs"]},
    "nuxt":            {"category": "web_framework", "weight": 0.75, "aliases": ["nuxtjs"]},
    "svelte":          {"category": "web_framework", "weight": 0.7, "aliases": []},
    "graphql":         {"category": "web_framework", "weight": 0.8, "aliases": []},
    "rest api":        {"category": "web_framework", "weight": 0.9, "aliases": ["restful", "rest", "api design"]},

    # ── Databases ───────────────────────────────────────────────────────────
    "sql":             {"category": "database", "weight": 1.0, "aliases": ["structured query language"]},
    "mysql":           {"category": "database", "weight": 0.85, "aliases": []},
    "postgresql":      {"category": "database", "weight": 0.9, "aliases": ["postgres", "psql"]},
    "mongodb":         {"category": "database", "weight": 0.85, "aliases": ["mongo"]},
    "redis":           {"category": "database", "weight": 0.8, "aliases": []},
    "elasticsearch":   {"category": "database", "weight": 0.75, "aliases": ["elastic", "elk"]},
    "cassandra":       {"category": "database", "weight": 0.7, "aliases": []},
    "dynamodb":        {"category": "database", "weight": 0.75, "aliases": ["dynamo"]},
    "sqlite":          {"category": "database", "weight": 0.65, "aliases": []},
    "oracle":          {"category": "database", "weight": 0.7, "aliases": []},
    "ms sql":          {"category": "database", "weight": 0.7, "aliases": ["mssql", "sql server"]},
    "neo4j":           {"category": "database", "weight": 0.65, "aliases": ["graph database"]},

    # ── Cloud & DevOps ──────────────────────────────────────────────────────
    "aws":             {"category": "cloud", "weight": 1.0, "aliases": ["amazon web services", "ec2", "s3", "lambda"]},
    "azure":           {"category": "cloud", "weight": 0.9, "aliases": ["microsoft azure"]},
    "gcp":             {"category": "cloud", "weight": 0.85, "aliases": ["google cloud", "google cloud platform"]},
    "docker":          {"category": "devops", "weight": 0.95, "aliases": ["containerization", "containers"]},
    "kubernetes":      {"category": "devops", "weight": 0.9, "aliases": ["k8s", "container orchestration"]},
    "terraform":       {"category": "devops", "weight": 0.85, "aliases": ["infrastructure as code", "iac"]},
    "ansible":         {"category": "devops", "weight": 0.75, "aliases": []},
    "jenkins":         {"category": "devops", "weight": 0.8, "aliases": []},
    "github actions":  {"category": "devops", "weight": 0.8, "aliases": ["github ci"]},
    "ci/cd":           {"category": "devops", "weight": 0.9, "aliases": ["continuous integration", "continuous deployment", "devops pipeline"]},
    "linux":           {"category": "devops", "weight": 0.85, "aliases": ["unix", "ubuntu", "centos", "debian"]},
    "git":             {"category": "devops", "weight": 0.95, "aliases": ["version control", "github", "gitlab", "bitbucket"]},

    # ── Data Science & ML ───────────────────────────────────────────────────
    "machine learning": {"category": "ml", "weight": 1.0, "aliases": ["ml", "predictive modeling"]},
    "deep learning":   {"category": "ml", "weight": 0.95, "aliases": ["neural networks", "dl"]},
    "tensorflow":      {"category": "ml", "weight": 0.9, "aliases": ["tf"]},
    "pytorch":         {"category": "ml", "weight": 0.9, "aliases": []},
    "scikit-learn":    {"category": "ml", "weight": 0.85, "aliases": ["sklearn", "scikit learn"]},
    "pandas":          {"category": "data", "weight": 0.9, "aliases": []},
    "numpy":           {"category": "data", "weight": 0.85, "aliases": []},
    "data analysis":   {"category": "data", "weight": 0.9, "aliases": ["data analytics", "statistical analysis"]},
    "data visualization": {"category": "data", "weight": 0.8, "aliases": ["data viz", "tableau", "power bi"]},
    "spark":           {"category": "data", "weight": 0.8, "aliases": ["apache spark", "pyspark"]},
    "hadoop":          {"category": "data", "weight": 0.7, "aliases": ["mapreduce", "hdfs"]},
    "nlp":             {"category": "ml", "weight": 0.85, "aliases": ["natural language processing", "text mining"]},
    "computer vision": {"category": "ml", "weight": 0.85, "aliases": ["cv", "image recognition"]},
    "mlops":           {"category": "ml", "weight": 0.8, "aliases": ["ml pipeline", "model deployment"]},
    "statistics":      {"category": "data", "weight": 0.85, "aliases": ["statistical modeling", "probability"]},

    # ── Design & Product ────────────────────────────────────────────────────
    "figma":           {"category": "design", "weight": 0.9, "aliases": []},
    "adobe xd":        {"category": "design", "weight": 0.8, "aliases": []},
    "photoshop":       {"category": "design", "weight": 0.75, "aliases": []},
    "illustrator":     {"category": "design", "weight": 0.7, "aliases": []},
    "ux design":       {"category": "design", "weight": 0.9, "aliases": ["user experience", "ux", "ui/ux"]},
    "ui design":       {"category": "design", "weight": 0.85, "aliases": ["user interface", "ui"]},
    "prototyping":     {"category": "design", "weight": 0.8, "aliases": []},
    "wireframing":     {"category": "design", "weight": 0.75, "aliases": []},
    "design systems":  {"category": "design", "weight": 0.8, "aliases": ["design system"]},

    # ── Soft Skills ─────────────────────────────────────────────────────────
    "leadership":      {"category": "soft", "weight": 0.8, "aliases": ["team lead", "leading teams"]},
    "communication":   {"category": "soft", "weight": 0.75, "aliases": ["verbal communication", "written communication"]},
    "problem solving": {"category": "soft", "weight": 0.8, "aliases": ["analytical thinking", "critical thinking"]},
    "teamwork":        {"category": "soft", "weight": 0.7, "aliases": ["collaboration", "cross-functional"]},
    "project management": {"category": "soft", "weight": 0.85, "aliases": ["pm", "project planning"]},
    "agile":           {"category": "methodology", "weight": 0.9, "aliases": ["agile methodology", "agile development"]},
    "scrum":           {"category": "methodology", "weight": 0.85, "aliases": ["scrum master", "sprint planning"]},
    "mentoring":       {"category": "soft", "weight": 0.75, "aliases": ["coaching", "mentorship"]},
    "stakeholder management": {"category": "soft", "weight": 0.8, "aliases": ["stakeholder communication"]},

    # ── Mobile ──────────────────────────────────────────────────────────────
    "react native":    {"category": "mobile", "weight": 0.85, "aliases": []},
    "flutter":         {"category": "mobile", "weight": 0.8, "aliases": []},
    "ios":             {"category": "mobile", "weight": 0.8, "aliases": ["xcode", "swift development"]},
    "android":         {"category": "mobile", "weight": 0.8, "aliases": ["android development", "kotlin android"]},
    "mobile development": {"category": "mobile", "weight": 0.85, "aliases": ["mobile app development"]},

    # ── Security ────────────────────────────────────────────────────────────
    "cybersecurity":   {"category": "security", "weight": 0.9, "aliases": ["security", "information security"]},
    "penetration testing": {"category": "security", "weight": 0.85, "aliases": ["pen testing", "pentesting"]},
    "owasp":           {"category": "security", "weight": 0.8, "aliases": []},
    "soc":             {"category": "security", "weight": 0.75, "aliases": ["security operations"]},
    "encryption":      {"category": "security", "weight": 0.75, "aliases": []},

    # ── Architecture ────────────────────────────────────────────────────────
    "microservices":   {"category": "architecture", "weight": 0.9, "aliases": ["microservice architecture"]},
    "system design":   {"category": "architecture", "weight": 0.9, "aliases": ["distributed systems"]},
    "data structures": {"category": "architecture", "weight": 0.85, "aliases": ["dsa", "algorithms"]},
    "algorithms":      {"category": "architecture", "weight": 0.85, "aliases": []},
    "api design":      {"category": "architecture", "weight": 0.85, "aliases": ["api development"]},
    "event driven":    {"category": "architecture", "weight": 0.8, "aliases": ["event-driven architecture", "kafka", "rabbitmq"]},
}

# Build reverse alias map for fast lookup
ALIAS_TO_SKILL = {}
for skill, meta in SKILLS_TAXONOMY.items():
    ALIAS_TO_SKILL[skill] = skill
    for alias in meta.get("aliases", []):
        ALIAS_TO_SKILL[alias] = skill


# ═══════════════════════════════════════════════════════════════════════════════
# ROLE PROFILES — ML-ready structured dataset
# ═══════════════════════════════════════════════════════════════════════════════

ROLE_PROFILES_DATASET = {

    "Software Engineer": {
        "required_skills": {
            "critical":   ["python", "java", "javascript", "sql", "git", "data structures", "algorithms"],
            "important":  ["docker", "aws", "rest api", "linux", "ci/cd", "system design"],
            "nice":       ["kubernetes", "graphql", "terraform", "microservices"],
        },
        "semantic_keywords": [
            "software development", "backend", "frontend", "full stack", "coding",
            "debugging", "code review", "version control", "testing", "agile",
            "software engineer", "developer", "programming", "architecture",
        ],
        "min_experience": 0,
        "max_experience": 5,
        "required_necessities": ["problem solving", "database knowledge", "api development"],
        "preferred_certs": ["AWS Certified", "Azure Fundamentals", "Google Associate"],
        "degree": ["computer science", "engineering", "information technology", "software engineering"],
        "action_verbs": ["developed", "implemented", "architected", "engineered", "deployed", "optimized"],
    },

    "Senior Software Engineer": {
        "required_skills": {
            "critical":   ["python", "java", "javascript", "sql", "system design", "microservices", "git"],
            "important":  ["docker", "kubernetes", "aws", "rest api", "ci/cd", "linux", "algorithms"],
            "nice":       ["terraform", "graphql", "event driven", "redis", "elasticsearch"],
        },
        "semantic_keywords": [
            "senior developer", "tech lead", "architecture", "scalability", "distributed systems",
            "mentoring", "code review", "performance optimization", "team leadership",
        ],
        "min_experience": 5,
        "max_experience": 10,
        "required_necessities": ["system design", "mentoring", "api design", "problem solving"],
        "preferred_certs": ["AWS Certified Solutions Architect", "Google Professional Cloud Architect"],
        "degree": ["computer science", "engineering", "information technology"],
        "action_verbs": ["architected", "led", "mentored", "designed", "scaled", "optimized"],
    },

    "Data Scientist": {
        "required_skills": {
            "critical":   ["python", "machine learning", "statistics", "sql", "data analysis", "pandas", "numpy"],
            "important":  ["scikit-learn", "tensorflow", "pytorch", "data visualization", "r"],
            "nice":       ["spark", "hadoop", "nlp", "computer vision", "mlops"],
        },
        "semantic_keywords": [
            "predictive modeling", "statistical analysis", "feature engineering", "model training",
            "data mining", "insights", "hypothesis testing", "regression", "classification",
            "clustering", "a/b testing", "experimentation", "business intelligence",
        ],
        "min_experience": 1,
        "max_experience": 7,
        "required_necessities": ["statistical modeling", "data analysis", "model evaluation"],
        "preferred_certs": ["Google Professional Data Engineer", "AWS Certified ML Specialist", "Coursera ML"],
        "degree": ["statistics", "mathematics", "computer science", "data science", "engineering"],
        "action_verbs": ["modeled", "analyzed", "predicted", "evaluated", "trained", "clustered"],
    },

    "Machine Learning Engineer": {
        "required_skills": {
            "critical":   ["python", "machine learning", "tensorflow", "pytorch", "scikit-learn", "docker"],
            "important":  ["mlops", "kubernetes", "aws", "spark", "sql", "git"],
            "nice":       ["nlp", "computer vision", "deep learning", "rust", "go"],
        },
        "semantic_keywords": [
            "model deployment", "ml pipeline", "training pipelines", "inference", "model optimization",
            "feature engineering", "model monitoring", "data pipeline", "production ml",
        ],
        "min_experience": 2,
        "max_experience": 8,
        "required_necessities": ["model deployment", "ml pipeline", "feature engineering"],
        "preferred_certs": ["AWS ML Specialist", "TensorFlow Developer Certificate"],
        "degree": ["computer science", "machine learning", "artificial intelligence", "engineering"],
        "action_verbs": ["trained", "deployed", "optimized", "engineered", "scaled", "automated"],
    },

    "Frontend Developer": {
        "required_skills": {
            "critical":   ["javascript", "typescript", "react", "html", "css"],
            "important":  ["next.js", "vue", "angular", "rest api", "git", "figma"],
            "nice":       ["graphql", "react native", "tailwind", "webpack", "testing"],
        },
        "semantic_keywords": [
            "web development", "responsive design", "ui components", "user interface",
            "browser compatibility", "performance optimization", "spa", "pwa",
        ],
        "min_experience": 0,
        "max_experience": 5,
        "required_necessities": ["responsive design", "browser compatibility", "component development"],
        "preferred_certs": ["Meta Frontend Developer", "Google UX Design"],
        "degree": ["computer science", "web development", "design", "engineering"],
        "action_verbs": ["designed", "built", "implemented", "developed", "optimized", "created"],
    },

    "Backend Developer": {
        "required_skills": {
            "critical":   ["python", "java", "node.js", "sql", "rest api", "git"],
            "important":  ["docker", "postgresql", "redis", "linux", "aws"],
            "nice":       ["kubernetes", "graphql", "microservices", "event driven"],
        },
        "semantic_keywords": [
            "server-side development", "api development", "database design", "server architecture",
            "scalability", "performance optimization", "security",
        ],
        "min_experience": 1,
        "max_experience": 6,
        "required_necessities": ["api development", "database design", "server deployment"],
        "preferred_certs": ["AWS Certified Developer", "Oracle Java"],
        "degree": ["computer science", "engineering", "software engineering"],
        "action_verbs": ["developed", "designed", "implemented", "optimized", "deployed", "scaled"],
    },

    "Full Stack Developer": {
        "required_skills": {
            "critical":   ["javascript", "react", "node.js", "sql", "git"],
            "important":  ["python", "docker", "aws", "rest api", "mongodb"],
            "nice":       ["typescript", "next.js", "kubernetes", "graphql"],
        },
        "semantic_keywords": [
            "full stack", "end-to-end development", "frontend and backend", "web application",
            "client and server", "react and node",
        ],
        "min_experience": 1,
        "max_experience": 6,
        "required_necessities": ["frontend development", "backend development", "database management"],
        "preferred_certs": [],
        "degree": ["computer science", "software engineering", "web development"],
        "action_verbs": ["built", "developed", "architected", "designed", "deployed"],
    },

    "DevOps Engineer": {
        "required_skills": {
            "critical":   ["docker", "kubernetes", "linux", "ci/cd", "git", "aws"],
            "important":  ["terraform", "ansible", "python", "bash", "jenkins"],
            "nice":       ["gcp", "azure", "prometheus", "grafana", "elasticsearch"],
        },
        "semantic_keywords": [
            "infrastructure automation", "continuous integration", "deployment pipelines",
            "infrastructure as code", "monitoring", "reliability", "sre", "site reliability",
        ],
        "min_experience": 2,
        "max_experience": 8,
        "required_necessities": ["infrastructure automation", "monitoring", "ci/cd pipeline"],
        "preferred_certs": ["AWS DevOps Engineer", "CKA Kubernetes", "HashiCorp Terraform"],
        "degree": ["computer science", "engineering", "systems administration"],
        "action_verbs": ["automated", "deployed", "provisioned", "monitored", "optimized", "migrated"],
    },

    "Data Engineer": {
        "required_skills": {
            "critical":   ["python", "sql", "spark", "hadoop", "data pipelines", "aws"],
            "important":  ["airflow", "kafka", "docker", "postgresql", "git"],
            "nice":       ["scala", "dbt", "snowflake", "kubernetes"],
        },
        "semantic_keywords": [
            "etl", "data pipeline", "data warehouse", "data lake", "batch processing",
            "streaming data", "data ingestion", "data transformation",
        ],
        "min_experience": 1,
        "max_experience": 7,
        "required_necessities": ["etl development", "data pipeline", "data warehouse"],
        "preferred_certs": ["AWS Certified Data Analytics", "Google Professional Data Engineer"],
        "degree": ["computer science", "data engineering", "statistics", "mathematics"],
        "action_verbs": ["built", "developed", "engineered", "processed", "transformed", "optimized"],
    },

    "Product Manager": {
        "required_skills": {
            "critical":   ["product management", "agile", "stakeholder management", "data analysis"],
            "important":  ["scrum", "sql", "figma", "project management", "communication"],
            "nice":       ["jira", "python", "machine learning", "a/b testing"],
        },
        "semantic_keywords": [
            "product strategy", "roadmap", "okrs", "go-to-market", "product lifecycle",
            "user research", "competitive analysis", "product vision", "metrics",
        ],
        "min_experience": 2,
        "max_experience": 8,
        "required_necessities": ["product strategy", "roadmap planning", "stakeholder communication"],
        "preferred_certs": ["PMP", "PMI-ACP", "Product School"],
        "degree": ["business", "computer science", "engineering", "mba"],
        "action_verbs": ["led", "launched", "drove", "defined", "coordinated", "improved"],
    },

    "UX Designer": {
        "required_skills": {
            "critical":   ["ux design", "figma", "prototyping", "wireframing", "user research"],
            "important":  ["ui design", "adobe xd", "design systems", "usability testing"],
            "nice":       ["html", "css", "react", "illustrator", "photoshop"],
        },
        "semantic_keywords": [
            "user experience", "interaction design", "usability", "accessibility", "design thinking",
            "information architecture", "user journey", "persona", "design sprints",
        ],
        "min_experience": 1,
        "max_experience": 7,
        "required_necessities": ["user research", "prototyping", "usability testing"],
        "preferred_certs": ["Google UX Design", "Interaction Design Foundation"],
        "degree": ["design", "human-computer interaction", "psychology", "fine arts"],
        "action_verbs": ["designed", "researched", "tested", "created", "improved", "led"],
    },

    "Cybersecurity Analyst": {
        "required_skills": {
            "critical":   ["cybersecurity", "penetration testing", "owasp", "linux", "python"],
            "important":  ["soc", "encryption", "aws", "siem", "network security"],
            "nice":       ["malware analysis", "forensics", "cloud security", "incident response"],
        },
        "semantic_keywords": [
            "threat detection", "vulnerability assessment", "incident response", "security audit",
            "risk management", "compliance", "security protocols", "network monitoring",
        ],
        "min_experience": 1,
        "max_experience": 8,
        "required_necessities": ["threat detection", "security monitoring", "vulnerability management"],
        "preferred_certs": ["CISSP", "CEH", "CompTIA Security+", "OSCP"],
        "degree": ["cybersecurity", "computer science", "information security"],
        "action_verbs": ["secured", "detected", "monitored", "analyzed", "mitigated", "audited"],
    },

    "Mobile Developer": {
        "required_skills": {
            "critical":   ["react native", "flutter", "ios", "android", "javascript"],
            "important":  ["swift", "kotlin", "rest api", "git", "mobile development"],
            "nice":       ["firebase", "aws", "ci/cd", "testing"],
        },
        "semantic_keywords": [
            "mobile application", "app development", "cross-platform", "native development",
            "app store", "push notifications", "mobile ui",
        ],
        "min_experience": 1,
        "max_experience": 6,
        "required_necessities": ["mobile app development", "cross-platform development"],
        "preferred_certs": ["Google Associate Android Developer", "Apple Certified"],
        "degree": ["computer science", "software engineering", "mobile development"],
        "action_verbs": ["developed", "built", "published", "shipped", "designed", "optimized"],
    },
}

# ═══════════════════════════════════════════════════════════════════════════════
# SEMANTIC SYNONYMS — For fuzzy/semantic matching
# ═══════════════════════════════════════════════════════════════════════════════

SEMANTIC_GROUPS = [
    # Cloud
    {"aws", "amazon web services", "ec2", "s3", "lambda", "cloud computing"},
    {"azure", "microsoft azure", "azure devops"},
    {"gcp", "google cloud", "google cloud platform", "bigquery"},

    # ML
    {"machine learning", "ml", "predictive modeling", "statistical modeling"},
    {"deep learning", "neural networks", "artificial intelligence", "ai"},
    {"natural language processing", "nlp", "text mining", "text analytics"},

    # Databases
    {"sql", "database", "relational database", "rdbms"},
    {"nosql", "mongodb", "document database"},
    {"data warehouse", "snowflake", "redshift", "bigquery"},

    # DevOps
    {"ci/cd", "continuous integration", "continuous deployment", "devops pipeline"},
    {"containerization", "docker", "containers"},
    {"infrastructure as code", "iac", "terraform", "ansible"},

    # Methodology
    {"agile", "scrum", "kanban", "sprint", "agile methodology"},
    {"microservices", "service oriented architecture", "soa"},

    # Design
    {"ux", "user experience", "ux design", "ui/ux"},
    {"figma", "design tool", "prototyping tool"},
]

# Build semantic group map
SEMANTIC_MAP = {}
for group in SEMANTIC_GROUPS:
    for term in group:
        SEMANTIC_MAP[term] = group


# ═══════════════════════════════════════════════════════════════════════════════
# ACTION VERBS DATASET
# ═══════════════════════════════════════════════════════════════════════════════

POWER_VERBS_DATASET = {
    "Leadership":    ["Led", "Directed", "Spearheaded", "Championed", "Orchestrated", "Mentored", "Guided", "Managed"],
    "Achievement":   ["Delivered", "Achieved", "Exceeded", "Surpassed", "Accelerated", "Transformed", "Drove", "Won"],
    "Technical":     ["Architected", "Engineered", "Developed", "Implemented", "Optimized", "Automated", "Built", "Designed"],
    "Analysis":      ["Analyzed", "Evaluated", "Assessed", "Synthesized", "Modeled", "Diagnosed", "Researched", "Investigated"],
    "Collaboration": ["Collaborated", "Coordinated", "Facilitated", "Partnered", "Aligned", "Unified", "Supported"],
    "Growth":        ["Grew", "Scaled", "Expanded", "Increased", "Boosted", "Doubled", "Tripled", "Improved"],
    "Launch":        ["Launched", "Deployed", "Released", "Shipped", "Published", "Introduced", "Initiated"],
}

WEAK_VERBS_DATASET = [
    "responsible for", "worked on", "helped with", "assisted in",
    "involved in", "participated in", "did", "made", "handled",
    "managed to", "tried to", "tasked with", "in charge of",
    "duties included", "was responsible", "had experience",
]

# ═══════════════════════════════════════════════════════════════════════════════
# CERTIFICATIONS DATASET
# ═══════════════════════════════════════════════════════════════════════════════

CERTIFICATIONS_DATASET = [
    # Cloud
    "AWS Certified Solutions Architect", "AWS Certified Developer", "AWS DevOps Engineer",
    "AWS Certified ML Specialist", "Azure Administrator", "Azure Developer",
    "Google Professional Cloud Architect", "Google Professional Data Engineer",
    "Google Associate Cloud Engineer",
    # Data & ML
    "TensorFlow Developer Certificate", "Coursera Machine Learning",
    "Databricks Certified", "Snowflake SnowPro",
    # Security
    "CISSP", "CEH", "CompTIA Security+", "OSCP", "CompTIA CySA+",
    # Project Management
    "PMP", "PMI-ACP", "CAPM", "Scrum Master (CSM)", "SAFe",
    # Development
    "Oracle Java SE", "Meta Frontend Developer Professional",
    "CKA Kubernetes", "HashiCorp Terraform Associate",
    # Design
    "Google UX Design", "Interaction Design Foundation",
]

# ═══════════════════════════════════════════════════════════════════════════════
# INDUSTRY TIPS DATASET
# ═══════════════════════════════════════════════════════════════════════════════

INDUSTRY_TIPS_DATASET = {
    "Software Engineer": [
        ("System Design", "Mention scalability metrics — e.g., 'handled 10K RPS'"),
        ("Open Source", "Reference any OSS contributions or popular repos"),
        ("Code Quality", "Cite test coverage %, code review experience, or CI/CD pipelines"),
        ("Architecture", "Use terms: microservices, event-driven, CQRS, DDD"),
    ],
    "Data Scientist": [
        ("Model Metrics", "Always cite accuracy, F1, AUC, or RMSE for models"),
        ("Data Scale", "Mention dataset size — '10GB clickstream data', '5M rows'"),
        ("Business Impact", "Tie ML results to revenue or cost savings"),
        ("Tools", "List versioning tools: DVC, MLflow, Weights & Biases"),
    ],
    "Product Manager": [
        ("OKRs & Metrics", "Tie every feature to a metric: DAU, retention, NPS, revenue"),
        ("Stakeholders", "Quantify the breadth: 'aligned 5 cross-functional teams'"),
        ("Roadmap", "Mention how you prioritize — RICE, MoSCoW, etc."),
        ("Discovery", "Cite user interviews, A/B tests, or usability sessions"),
    ],
    "UX Designer": [
        ("Research Methods", "Name your methods: usability tests, card sorting, heatmaps"),
        ("Outcomes", "Link design decisions to conversion or satisfaction metrics"),
        ("Tooling", "List design system experience — Storybook, Figma tokens"),
        ("Accessibility", "Mention WCAG 2.1 compliance or inclusive design practices"),
    ],
    "DevOps Engineer": [
        ("Uptime SLAs", "Mention reliability targets: '99.9% uptime', 'MTTR < 5 min'"),
        ("Automation", "Quantify automation savings — 'reduced deployment time by 60%'"),
        ("Scale", "Mention infrastructure scale — '200 services', '50TB data'"),
        ("Security", "Reference shift-left security, SAST/DAST integrations"),
    ],
    "Machine Learning Engineer": [
        ("Model Performance", "Always include inference latency, throughput metrics"),
        ("Pipeline Scale", "Mention data volumes — 'processed 1TB daily'"),
        ("Production", "Highlight production ML experience — monitoring, retraining"),
        ("Frameworks", "Name both training (PyTorch) and serving (TorchServe, TFServing) stacks"),
    ],
}
