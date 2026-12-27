"""Structured reference catalogs for 8 core student career paths.

Used both as grounded context for Gemini prompts and as clearly labelled
demo-mode fallback data when GEMINI_API_KEY is not configured.
"""

from typing import Any

CAREER_CATALOG: dict[str, dict[str, Any]] = {
    "Full Stack Developer": {
        "description": "Builds end-to-end web applications covering responsive user interfaces, backend REST APIs, databases, authentication, and deployment.",
        "required_skills": [
            "HTML5", "CSS3", "JavaScript", "React", "TypeScript", "Python", "FastAPI",
            "REST APIs", "SQL", "PostgreSQL", "Git", "Authentication & JWT", "Testing", "Deployment"
        ],
        "programming_languages": ["JavaScript", "TypeScript", "Python", "SQL"],
        "tools_technologies": ["React", "Tailwind CSS", "FastAPI", "PostgreSQL", "Docker", "Git & GitHub", "Vite", "Postman"],
        "possible_roles": ["Full Stack Developer", "Web Application Developer", "Software Engineer (Web)", "Junior SDE"],
        "learning_resources": [
            {"title": "MDN Web Docs – Learn Web Development", "url": "https://developer.mozilla.org/en-US/docs/Learn", "type": "Documentation"},
            {"title": "React Official Tutorial", "url": "https://react.dev/learn", "type": "Interactive Guide"},
            {"title": "FastAPI Official User Guide", "url": "https://fastapi.tiangolo.com/tutorial/", "type": "Documentation"},
            {"title": "SQLBolt Interactive Lessons", "url": "https://sqlbolt.com/", "type": "Interactive Course"},
        ],
        "suggested_projects": [
            "Student Expense & Budget Tracker (React + FastAPI + SQLite)",
            "Campus Placement Portal with Role-Based Auth",
            "Real-Time Study Group Kanban Board",
        ],
        "interest_keywords": ["web", "frontend", "backend", "full stack", "apps", "saas", "ui", "api", "websites"],
        "roadmap_topics": [
            ("HTML5 Fundamentals", "Semantic markup, forms, accessibility, and document structure.", ["Write semantic HTML5 pages", "Build accessible forms with validation", "Understand SEO meta tags"], "4 days", "Beginner"),
            ("CSS3 & Responsive Layouts", "Flexbox, Grid, media queries, animations, and Tailwind utility workflows.", ["Build mobile-first layouts with Flexbox and Grid", "Create responsive navigation bars", "Style components consistently with Tailwind CSS"], "1 week", "Beginner"),
            ("Modern JavaScript (ES6+)", "Core syntax, async/await, DOM manipulation, closures, and Fetch API.", ["Master array methods and destructuring", "Handle asynchronous API calls with async/await", "Debug browser code using DevTools"], "2 weeks", "Beginner"),
            ("React.js & Component State", "Components, hooks, routing, forms, and API state management.", ["Compose reusable React components", "Manage state with useState/useEffect/useContext", "Implement protected client-side routing"], "2 weeks", "Intermediate"),
            ("Python & Backend Foundations", "Pythonic data structures, virtual environments, OOP, and error handling.", ["Write clean typed Python modules", "Handle exceptions and logging", "Structure backend projects properly"], "1 week", "Beginner"),
            ("FastAPI & REST API Design", "Routes, Pydantic validation, dependency injection, JWT authentication, and CORS.", ["Design RESTful CRUD endpoints", "Validate payloads with Pydantic", "Implement secure JWT auth flows"], "2 weeks", "Intermediate"),
            ("SQL & Relational Databases", "Schema design, normalization, joins, indexing, and SQLAlchemy ORM.", ["Model normalized 1-to-many relationships", "Write analytical SQL joins and aggregations", "Integrate SQLAlchemy with SQLite/PostgreSQL"], "1.5 weeks", "Intermediate"),
            ("Git, GitHub & Collaboration", "Branching strategies, pull requests, code reviews, and CI basics.", ["Use feature branches and clean commit messages", "Resolve merge conflicts confidently", "Document projects with clear READMEs"], "4 days", "Beginner"),
            ("Full Stack Capstone Project", "Connect frontend, backend, database, auth, and deploy live.", ["Integrate frontend with authenticated APIs", "Handle loading, empty, and error states", "Deploy backend and frontend with env vars"], "2 weeks", "Advanced"),
            ("Interview & System Readiness", "DSA basics, web security (OWASP), API scaling, and behavioral prep.", ["Explain end-to-end request lifecycle", "Solve common JavaScript/Python coding tasks", "Prepare STAR stories around your capstone"], "1.5 weeks", "Intermediate"),
        ],
    },
    "Software Developer": {
        "description": "Designs, builds, tests, and maintains reliable software systems using strong computer science fundamentals, algorithms, and clean architecture.",
        "required_skills": [
            "Data Structures", "Algorithms", "Object-Oriented Programming", "Python", "Java", "C++",
            "SQL", "Git", "Unit Testing", "System Design Basics", "Debugging", "Problem Solving", "REST APIs"
        ],
        "programming_languages": ["Java", "Python", "C++", "SQL"],
        "tools_technologies": ["Git & GitHub", "VS Code", "IntelliJ IDEA", "JUnit / Pytest", "Docker", "Linux CLI", "Postman"],
        "possible_roles": ["Software Development Engineer (SDE)", "Backend Developer", "Application Developer", "Associate Engineer"],
        "learning_resources": [
            {"title": "NeetCode DSA Roadmap", "url": "https://neetcode.io/roadmap", "type": "Practice Guide"},
            {"title": "Refactoring Guru – Design Patterns", "url": "https://refactoring.guru/design-patterns", "type": "Reference"},
            {"title": "MIT Missing Semester of CS", "url": "https://missing.csail.mit.edu/", "type": "Lecture Series"},
        ],
        "suggested_projects": [
            "CLI Task Scheduler with Priority Queues",
            "Library Management System with OOP & SQL",
            "URL Shortener Service with Analytics & Rate Limiting",
        ],
        "interest_keywords": ["software", "coding", "algorithms", "dsa", "backend", "systems", "java", "c++", "problem solving"],
        "roadmap_topics": [
            ("Programming Logic & Clean Code", "Master core syntax, modularity, typing, and debugging.", ["Write readable modular functions", "Trace time and space complexity", "Use a debugger effectively"], "1 week", "Beginner"),
            ("Object-Oriented Design", "Encapsulation, inheritance, polymorphism, SOLID principles, and design patterns.", ["Apply SOLID principles to mini-apps", "Implement Strategy and Factory patterns", "Model real-world entities with classes"], "1.5 weeks", "Intermediate"),
            ("Core Data Structures", "Arrays, strings, hash maps, linked lists, stacks, queues, trees, and graphs.", ["Choose optimal data structures by trade-offs", "Implement trees and graph traversals", "Solve 40+ targeted practice problems"], "3 weeks", "Intermediate"),
            ("Algorithms & Problem Solving", "Sorting, binary search, recursion, dynamic programming, and greedy strategies.", ["Recognize sliding window & two-pointer patterns", "Break down DP problems with memoization", "Communicate edge cases clearly"], "3 weeks", "Advanced"),
            ("SQL & Database Internals", "Queries, transactions, ACID properties, and indexing fundamentals.", ["Write multi-table joins and subqueries", "Explain ACID and isolation levels", "Use indexes to optimize slow queries"], "1.5 weeks", "Intermediate"),
            ("Linux CLI & Git Workflows", "Shell commands, scripting, Git branching, rebasing, and code reviews.", ["Navigate and script workflows in bash/PowerShell", "Manage PRs and resolve conflicts cleanly", "Automate builds with scripts"], "1 week", "Beginner"),
            ("Automated Testing & Quality", "Unit tests, integration tests, mocking, and edge-case coverage.", ["Write pytest/JUnit test suites", "Mock external dependencies", "Set up a basic GitHub Actions CI check"], "1 week", "Intermediate"),
            ("Low-Level & System Design Basics", "REST APIs, caching, queues, load balancing, and scalability fundamentals.", ["Design a URL shortener or chat backend", "Understand caching trade-offs", "Document architecture diagrams"], "2 weeks", "Advanced"),
        ],
    },
    "Data Analyst": {
        "description": "Transforms raw datasets into actionable business insights through SQL querying, Python data analysis, statistical thinking, and interactive dashboards.",
        "required_skills": [
            "SQL", "Excel", "Python", "Pandas", "NumPy", "Data Cleaning", "Data Visualization",
            "Statistics", "Power BI", "Tableau", "EDA", "Storytelling with Data", "Dashboarding"
        ],
        "programming_languages": ["SQL", "Python", "DAX"],
        "tools_technologies": ["Excel", "Power BI", "Tableau", "Jupyter Notebook", "Pandas", "PostgreSQL", "Matplotlib", "Seaborn"],
        "possible_roles": ["Data Analyst", "Business Intelligence Analyst", "Product Analyst", "Reporting Analyst"],
        "learning_resources": [
            {"title": "Kaggle Learn – Pandas & Data Visualization", "url": "https://www.kaggle.com/learn", "type": "Interactive Course"},
            {"title": "Mode SQL Tutorial", "url": "https://mode.com/sql-tutorial/", "type": "Tutorial"},
            {"title": "Microsoft Power BI Learning Path", "url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi", "type": "Documentation"},
        ],
        "suggested_projects": [
            "College Placement Trends Interactive Dashboard",
            "E-Commerce Sales Funnel & Churn Analysis",
            "Public Transport Delay Exploratory Data Analysis",
        ],
        "interest_keywords": ["data", "analytics", "excel", "sql", "bi", "dashboard", "business", "statistics", "charts"],
        "roadmap_topics": [
            ("Spreadsheet Analytics (Excel)", "Formulas, pivot tables, lookups, conditional formatting, and quick charts.", ["Clean messy CSVs with Excel formulas", "Build dynamic pivot table summaries", "Create executive KPI cards"], "1 week", "Beginner"),
            ("SQL for Analytics", "Filtering, aggregations, window functions, CTEs, and query optimization.", ["Write GROUP BY and HAVING reports", "Use ROW_NUMBER, RANK, and LAG", "Structure readable CTE pipelines"], "2 weeks", "Beginner"),
            ("Python & Pandas Foundations", "DataFrames, merging, missing value handling, and grouped analysis.", ["Load and profile real datasets", "Clean duplicates, nulls, and outliers", "Automate weekly CSV reporting"], "2 weeks", "Intermediate"),
            ("Statistics & Hypothesis Testing", "Mean/variance, distributions, correlation, p-values, and A/B testing.", ["Interpret confidence intervals accurately", "Avoid correlation vs causation traps", "Design basic A/B test evaluations"], "1.5 weeks", "Intermediate"),
            ("Data Visualization & Storytelling", "Chart selection, Matplotlib, Seaborn, and narrative dashboards.", ["Match chart types to analytical questions", "Design clutter-free visual comparisons", "Write concise insight takeaways"], "1.5 weeks", "Intermediate"),
            ("BI Tools (Power BI / Tableau)", "Data modeling, DAX measures, calculated fields, and interactive slicers.", ["Build star-schema data models", "Create drill-down KPI dashboards", "Publish portfolio-ready reports"], "2 weeks", "Intermediate"),
            ("End-to-End Analytics Capstone", "Pick a real dataset, clean, analyze, visualize, and present recommendations.", ["Frame clear business questions", "Combine SQL + Python + BI in one workflow", "Present findings in a 2-minute summary"], "2 weeks", "Advanced"),
            ("Case Study & Interview Prep", "SQL live coding, metric design, guesstimates, and portfolio storytelling.", ["Solve timed SQL window function questions", "Define KPIs for product scenarios", "Walk interviewers through your dashboard"], "1 week", "Intermediate"),
        ],
    },
    "AI/ML Engineer": {
        "description": "Builds, evaluates, and deploys machine learning and generative AI systems—from data pipelines and classical ML to deep learning and LLM applications.",
        "required_skills": [
            "Python", "Mathematics & Linear Algebra", "Statistics", "NumPy", "Pandas", "Scikit-Learn",
            "Machine Learning", "Deep Learning", "PyTorch", "NLP", "Prompt Engineering", "RAG", "Model Evaluation", "MLOps"
        ],
        "programming_languages": ["Python", "SQL"],
        "tools_technologies": ["PyTorch", "Scikit-Learn", "Hugging Face", "Gemini API", "Jupyter", "Docker", "FastAPI", "Git"],
        "possible_roles": ["AI/ML Engineer", "Machine Learning Engineer", "Applied AI Developer", "NLP Engineer"],
        "learning_resources": [
            {"title": "fast.ai Practical Deep Learning", "url": "https://course.fast.ai/", "type": "Course"},
            {"title": "Google Machine Learning Crash Course", "url": "https://developers.google.com/machine-learning/crash-course", "type": "Course"},
            {"title": "Gemini API Quickstart Docs", "url": "https://ai.google.dev/gemini-api/docs", "type": "Documentation"},
        ],
        "suggested_projects": [
            "Campus Notes RAG Q&A Assistant",
            "Student Performance Early-Warning Predictor",
            "Fake News & Sentiment Classifier API",
        ],
        "interest_keywords": ["ai", "ml", "machine learning", "deep learning", "nlp", "llm", "genai", "neural", "data science", "computer vision"],
        "roadmap_topics": [
            ("Python & Scientific Stack", "NumPy vectorization, Pandas data wrangling, and visualization.", ["Manipulate tensors/arrays efficiently", "Perform exploratory analysis on datasets", "Write reproducible notebooks and scripts"], "1.5 weeks", "Beginner"),
            ("Math & Statistics for ML", "Linear algebra, probability, gradients, and statistical inference.", ["Understand dot products and matrices", "Interpret probability distributions and Bayes rule", "Grasp gradient descent intuition"], "2 weeks", "Intermediate"),
            ("Supervised & Unsupervised ML", "Regression, trees, boosting, clustering, and scikit-learn pipelines.", ["Train and compare baseline models", "Prevent data leakage with pipelines", "Tune hyperparameters with cross-validation"], "2.5 weeks", "Intermediate"),
            ("Model Evaluation & Diagnostics", "Confusion matrix, ROC-AUC, precision/recall, bias-variance, and calibration.", ["Pick metrics aligned with problem cost", "Diagnose overfitting and underfitting", "Perform systematic error analysis"], "1 week", "Intermediate"),
            ("Deep Learning & PyTorch", "Neural networks, backpropagation, CNNs, and transfer learning.", ["Build and train PyTorch training loops", "Fine-tune pretrained vision or text models", "Save checkpoints and track validation loss"], "3 weeks", "Advanced"),
            ("LLMs, Prompting & RAG", "Embeddings, vector search, grounded prompting, and hallucination checks.", ["Build structured JSON LLM prompts", "Implement retrieval-augmented generation", "Evaluate response faithfulness"], "2 weeks", "Intermediate"),
            ("Model Serving & MLOps Basics", "Serve ML/AI models via FastAPI, Docker, monitoring, and logging.", ["Package inference endpoints securely", "Track model versions and latency", "Deploy a live AI demo app"], "2 weeks", "Advanced"),
        ],
    },
    "Embedded Systems Engineer": {
        "description": "Develops firmware and hardware-software integrated systems for microcontrollers, IoT devices, robotics, automotive units, and smart electronics.",
        "required_skills": [
            "C Programming", "C++", "Microcontrollers", "Embedded C", "Digital Electronics",
            "UART / SPI / I2C", "RTOS", "PCB Basics", "Sensors & Actuators", "Debugging", "IoT", "Linux Embedded", "Git"
        ],
        "programming_languages": ["C", "C++", "Python"],
        "tools_technologies": ["STM32", "ESP32", "Arduino", "FreeRTOS", "PlatformIO", "Oscilloscope / Logic Analyzer", "KiCad", "Git"],
        "possible_roles": ["Embedded Software Engineer", "Firmware Engineer", "IoT Developer", "Robotics Engineer"],
        "learning_resources": [
            {"title": "Embedded.fm Learning Resources", "url": "https://embedded.fm/", "type": "Community Guide"},
            {"title": "ESP-IDF Official Programming Guide", "url": "https://docs.espressif.com/projects/esp-idf/en/latest/", "type": "Documentation"},
            {"title": "FreeRTOS Official Documentation", "url": "https://www.freertos.org/Documentation/RTOS_book.html", "type": "Book"},
        ],
        "suggested_projects": [
            "Smart Energy Meter with ESP32 & MQTT Dashboard",
            "Real-Time Sensor Logger on STM32 with FreeRTOS",
            "Automated Greenhouse Moisture & Alert Controller",
        ],
        "interest_keywords": ["embedded", "iot", "hardware", "ece", "eee", "electronics", "microcontroller", "robotics", "arduino", "esp32", "firmware"],
        "roadmap_topics": [
            ("C Programming Mastery", "Pointers, memory layout, bit manipulation, structs, and volatile keyword.", ["Use bitwise ops for register flags", "Avoid undefined behavior and memory leaks", "Write hardware-independent C modules"], "2 weeks", "Beginner"),
            ("Digital Electronics & Circuits", "Logic gates, pull-ups, voltage dividers, ADCs, PWM, and datasheets.", ["Read microcontroller pinouts and schematics", "Calculate safe resistor/current limits", "Interface LEDs, buttons, and sensors"], "1.5 weeks", "Beginner"),
            ("Microcontroller Architecture", "GPIO, timers, interrupts, clock trees, and low-power sleep modes.", ["Configure timers and external interrupts", "Write non-blocking state machines", "Compare ARM Cortex-M and ESP32 architectures"], "2 weeks", "Intermediate"),
            ("Communication Protocols", "UART, I2C, SPI, CAN basics, and debugging with logic analyzers.", ["Read sensor data over I2C and SPI", "Build reliable UART serial protocols", "Inspect waveform timings"], "2 weeks", "Intermediate"),
            ("Real-Time Operating Systems", "FreeRTOS tasks, queues, semaphores, mutexes, and deadlock avoidance.", ["Split firmware into prioritized tasks", "Share data safely with queues", "Prevent stack overflows and race conditions"], "2 weeks", "Advanced"),
            ("IoT Connectivity & Security", "Wi-Fi/BLE, MQTT, TLS basics, and OTA firmware updates.", ["Publish telemetry securely via MQTT", "Handle reconnects and watchdog timers", "Understand firmware signing basics"], "1.5 weeks", "Intermediate"),
            ("Embedded Capstone & Testing", "Build a reliable end-to-end device prototype with documentation.", ["Write host-side unit tests for logic", "Design a clean enclosure or block diagram", "Record a live hardware demo video"], "2 weeks", "Advanced"),
        ],
    },
    "Cybersecurity Engineer": {
        "description": "Protects networks, web applications, cloud infrastructure, and student/enterprise data through defensive engineering, ethical testing, and incident response.",
        "required_skills": [
            "Networking", "Linux", "TCP/IP & DNS", "Web Security (OWASP)", "Python", "Bash",
            "Cryptography Basics", "IAM", "Vulnerability Assessment", "SIEM", "Threat Modeling", "Incident Response", "Git"
        ],
        "programming_languages": ["Python", "Bash", "SQL"],
        "tools_technologies": ["Wireshark", "Nmap", "Burp Suite", "OWASP ZAP", "Kali Linux", "Splunk / Wazuh", "Docker", "Git"],
        "possible_roles": ["Cybersecurity Analyst", "SOC Analyst", "Application Security Engineer", "Junior Penetration Tester"],
        "learning_resources": [
            {"title": "PortSwigger Web Security Academy", "url": "https://portswigger.net/web-security", "type": "Interactive Labs"},
            {"title": "TryHackMe Pre-Security Path", "url": "https://tryhackme.com/", "type": "Hands-on Platform"},
            {"title": "OWASP Top 10 Guide", "url": "https://owasp.org/www-project-top-ten/", "type": "Reference"},
        ],
        "suggested_projects": [
            "Secure Log Analyzer & Brute-Force Detector in Python",
            "Home Lab SIEM Setup with Wazuh",
            "OWASP Top 10 Remediation Audit on a Demo Web App",
        ],
        "interest_keywords": ["security", "cyber", "hacking", "ethical", "network", "soc", "infosec", "privacy", "penetration", "ctf"],
        "roadmap_topics": [
            ("Networking Fundamentals", "OSI model, TCP/IP, DNS, HTTP/TLS, subnets, and packet inspection.", ["Trace HTTP and TLS handshakes", "Analyze packet captures in Wireshark", "Understand firewalls and NAT"], "2 weeks", "Beginner"),
            ("Linux & Command Line Fluency", "Permissions, processes, systemd, SSH hardening, and bash scripting.", ["Manage Linux users and file permissions", "Audit running services and open ports", "Automate log checks with bash"], "1.5 weeks", "Beginner"),
            ("Applied Cryptography Basics", "Hashing, salting, symmetric vs asymmetric encryption, JWTs, and TLS.", ["Distinguish encryption, encoding, and hashing", "Explain bcrypt/argon2 password storage", "Spot weak crypto patterns"], "1 week", "Intermediate"),
            ("Web Application Security", "OWASP Top 10: SQLi, XSS, CSRF, broken auth, SSRF, and secure coding.", ["Identify and patch common web flaws", "Practice safely in legal lab environments", "Apply parameterized queries and CSP"], "2.5 weeks", "Intermediate"),
            ("Security Operations & SIEM", "Log aggregation, alerting rules, threat hunting, and incident response.", ["Write detection rules for suspicious logins", "Triage alerts systematically", "Document post-incident timelines"], "2 weeks", "Intermediate"),
            ("Python for Security Automation", "Parsing logs, checking API headers, and building defensive scripts.", ["Build a secure HTTP header auditor", "Automate dependency vulnerability checks", "Parse JSON/CSV security feeds"], "1.5 weeks", "Intermediate"),
            ("Cloud & IAM Security Basics", "Least privilege, secret management, container scanning, and security reviews.", ["Write least-privilege IAM policies", "Scan Docker images for CVEs", "Keep secrets out of Git repos"], "1.5 weeks", "Advanced"),
        ],
    },
    "Cloud Engineer": {
        "description": "Designs, automates, and operates scalable cloud infrastructure, containers, CI/CD pipelines, and observability systems across AWS, GCP, or Azure.",
        "required_skills": [
            "Linux", "Networking", "Cloud Fundamentals", "Docker", "Kubernetes Basics", "CI/CD",
            "Terraform / IaC", "Python", "Bash", "IAM & Security", "Monitoring", "SQL", "Git"
        ],
        "programming_languages": ["Python", "Bash", "YAML", "HCL (Terraform)"],
        "tools_technologies": ["AWS / GCP / Azure", "Docker", "Kubernetes", "Terraform", "GitHub Actions", "Prometheus", "Grafana", "Nginx"],
        "possible_roles": ["Cloud Engineer", "DevOps Engineer", "Site Reliability Engineer (Junior)", "Platform Engineer"],
        "learning_resources": [
            {"title": "AWS Cloud Practitioner Essentials", "url": "https://explore.skillbuilder.aws/", "type": "Course"},
            {"title": "Docker Official Get Started Guide", "url": "https://docs.docker.com/get-started/", "type": "Documentation"},
            {"title": "Roadmap.sh DevOps Guide", "url": "https://roadmap.sh/devops", "type": "Roadmap"},
        ],
        "suggested_projects": [
            "Containerized Full Stack App with GitHub Actions CI/CD",
            "Infrastructure-as-Code Static Site & API on Free-Tier Cloud",
            "Dockerized Monitoring Stack with Prometheus & Grafana",
        ],
        "interest_keywords": ["cloud", "devops", "aws", "gcp", "azure", "docker", "kubernetes", "infrastructure", "linux", "sre", "deployment"],
        "roadmap_topics": [
            ("Linux Administration & Shell", "Users, services, networking commands, SSH, and shell automation.", ["Debug CPU/memory/disk bottlenecks", "Configure systemd services and Nginx", "Write safe idempotent shell scripts"], "1.5 weeks", "Beginner"),
            ("Networking for the Cloud", "VPCs, subnets, routing tables, load balancers, DNS, and TLS.", ["Design public vs private subnet layouts", "Configure reverse proxies and HTTPS", "Troubleshoot DNS resolution issues"], "1.5 weeks", "Intermediate"),
            ("Docker & Containerization", "Images, multi-stage builds, volumes, networks, and Docker Compose.", ["Write small secure Dockerfiles", "Orchestrate multi-service apps locally", "Scan container images for vulnerabilities"], "2 weeks", "Intermediate"),
            ("Core Cloud Services", "Compute, object storage, managed databases, IAM, and cost budgets.", ["Deploy a web API and database on cloud", "Apply least-privilege IAM roles", "Set billing alerts to avoid surprises"], "2 weeks", "Intermediate"),
            ("CI/CD Pipelines", "Automated testing, linting, container builds, and deployments via GitHub Actions.", ["Build PR test and lint workflows", "Automate Docker builds and pushes", "Manage pipeline secrets safely"], "1.5 weeks", "Intermediate"),
            ("Infrastructure as Code (Terraform)", "Providers, state management, modules, and repeatable environments.", ["Provision cloud resources with Terraform", "Organize variables and outputs cleanly", "Review plans before applying changes"], "2 weeks", "Advanced"),
            ("Observability & Kubernetes Intro", "Metrics, structured logs, alerts, pods, deployments, and services.", ["Collect app metrics with Prometheus/Grafana", "Deploy a stateless API to a local cluster", "Practice rolling updates and rollbacks"], "2 weeks", "Advanced"),
        ],
    },
    "UI/UX Designer": {
        "description": "Researches user needs and crafts intuitive, accessible, visually cohesive digital products through wireframing, prototyping, design systems, and usability testing.",
        "required_skills": [
            "User Research", "Information Architecture", "Wireframing", "Prototyping", "Figma",
            "Visual Hierarchy", "Typography", "Color Theory", "Design Systems", "Accessibility (WCAG)",
            "Usability Testing", "Responsive Design", "HTML/CSS Basics"
        ],
        "programming_languages": ["HTML", "CSS"],
        "tools_technologies": ["Figma", "FigJam", "Maze", "Notion", "Framer", "Tailwind CSS", "Storybook"],
        "possible_roles": ["UI/UX Designer", "Product Designer", "Interaction Designer", "UX Researcher"],
        "learning_resources": [
            {"title": "Figma Learn Design Basics", "url": "https://help.figma.com/hc/en-us/sections/4405269443991-Figma-for-beginners", "type": "Guide"},
            {"title": "Laws of UX", "url": "https://lawsofux.com/", "type": "Reference"},
            {"title": "Google UX Design Concepts", "url": "https://grow.google/certificates/ux-design/", "type": "Course Overview"},
        ],
        "suggested_projects": [
            "College Bus Tracking Mobile App UX Case Study",
            "Accessible Healthcare Appointment Booking Redesign",
            "SaaS Design System Component Kit in Figma",
        ],
        "interest_keywords": ["design", "ui", "ux", "figma", "product", "creative", "visual", "wireframe", "user research", "frontend"],
        "roadmap_topics": [
            ("UX Foundations & Human Factors", "Design thinking, empathy mapping, user journeys, and UX heuristics.", ["Conduct 3–5 structured user interviews", "Map pain points into opportunity flows", "Critique existing apps using Nielsen heuristics"], "1.5 weeks", "Beginner"),
            ("Information Architecture & Flows", "Sitemaps, navigation patterns, task flows, and edge-case states.", ["Organize content logically for mobile & web", "Design empty, loading, and error flows", "Reduce cognitive load in multi-step forms"], "1 week", "Beginner"),
            ("Wireframing & Rapid Iteration", "Low-fidelity sketching, layout exploration, and stakeholder feedback.", ["Sketch 3 layout concepts per screen", "Validate flows before visual polish", "Document rationale behind decisions"], "1 week", "Beginner"),
            ("Figma Mastery & Auto Layout", "Components, variants, constraints, variables, and interactive prototyping.", ["Build responsive frames with Auto Layout", "Create reusable button/card variants", "Link realistic clickable prototypes"], "2 weeks", "Intermediate"),
            ("Visual Design & Accessibility", "Typography scales, color contrast (WCAG AA), spacing, and iconography.", ["Pass WCAG contrast checks reliably", "Apply 4px/8px consistent spacing grids", "Balance emphasis through typographic scale"], "2 weeks", "Intermediate"),
            ("Design Systems & Dev Handoff", "Tokens, component specs, annotations, and basic HTML/CSS empathy.", ["Document states, spacing, and token names", "Communicate smoothly with developers", "Audit designs in real browser viewports"], "1.5 weeks", "Intermediate"),
            ("Usability Testing & Portfolio Case Study", "Moderated tests, iteration metrics, and storytelling for hiring managers.", ["Run a 5-user prototype usability test", "Synthesize findings into concrete redesigns", "Publish 2 end-to-end UX case studies"], "2.5 weeks", "Advanced"),
        ],
    },
}

ALL_CAREER_NAMES = list(CAREER_CATALOG.keys())


def normalize_skill(skill: str) -> str:
    return skill.strip().lower().replace(".", "").replace("-", " ").replace("_", " ")


def skills_match(user_skill: str, required_skill: str) -> bool:
    u = normalize_skill(user_skill)
    r = normalize_skill(required_skill)
    if not u or not r:
        return False
    if u == r:
        return True
    # Common alias matching
    aliases = {
        "js": "javascript",
        "ts": "typescript",
        "py": "python",
        "reactjs": "react",
        "nodejs": "node",
        "postgres": "postgresql",
        "html": "html5",
        "css": "css3",
        "rest": "rest apis",
        "api": "rest apis",
        "ml": "machine learning",
        "dl": "deep learning",
        "ai": "machine learning",
        "oop": "object oriented programming",
        "dsa": "data structures",
        "k8s": "kubernetes",
        "github": "git",
        "gitlab": "git",
        "embedded": "embedded c",
        "ux": "user research",
        "ui": "visual hierarchy",
        "owasp": "web security (owasp)",
    }
    u_exp = aliases.get(u, u)
    r_exp = aliases.get(r, r)
    if u_exp == r_exp:
        return True
    if len(u_exp) >= 3 and (u_exp in r_exp or r_exp in u_exp):
        return True
    return False


def get_career_entry(career_name: str) -> tuple[str, dict[str, Any]]:
    target = (career_name or "").strip().lower()
    for name, info in CAREER_CATALOG.items():
        if name.lower() == target:
            return name, info
    for name, info in CAREER_CATALOG.items():
        if target and (target in name.lower() or name.lower() in target):
            return name, info
    return "Full Stack Developer", CAREER_CATALOG["Full Stack Developer"]
