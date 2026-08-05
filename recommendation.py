"""
Recommendation Engine for AI Resume Analyzer
Provides job role prediction with confidence %, missing skills detection,
personalized project recommendations, and industry certification suggestions (including Infosys Springboard).
"""

from typing import Dict, List, Any, Tuple


class Recommender:
    """
    Recommender Engine matching resume skill profiles against target tech roles.
    Generates missing skill gaps, tailored project ideas, and certifications.
    """

    # Target Role Benchmark Profiles
    ROLE_PROFILES = {
        "Python Developer": {
            "critical_skills": ["Python", "Django", "Flask", "FastAPI", "SQL", "Git", "REST API", "Data Structures"],
            "optional_skills": ["Docker", "Redis", "PostgreSQL", "Celery", "AWS", "Unit Testing", "HTML/CSS"],
            "description": "Develops backend services, REST APIs, automation scripts, and database integrations using Python."
        },
        "Software Engineer": {
            "critical_skills": ["Python", "Java", "C++", "Data Structures", "Algorithms", "Git", "SQL", "OOP", "System Design"],
            "optional_skills": ["Docker", "Linux", "CI/CD", "Unit Testing", "Agile", "Microservices"],
            "description": "Designs, builds, and maintains reliable software systems and algorithmically efficient software solutions."
        },
        "Java Developer": {
            "critical_skills": ["Java", "Spring Boot", "Hibernate", "SQL", "REST API", "Git", "Maven", "OOP"],
            "optional_skills": ["Microservices", "Docker", "PostgreSQL", "Kafka", "AWS", "JUnit"],
            "description": "Builds scalable enterprise backend services and microservices architecture using Java and Spring ecosystem."
        },
        "Frontend Developer": {
            "critical_skills": ["JavaScript", "TypeScript", "React", "HTML5", "CSS3", "Tailwind", "Git", "REST API"],
            "optional_skills": ["Next.js", "Redux", "Vue.js", "GraphQL", "Webpack", "Figma"],
            "description": "Architects responsive, high-performance web user interfaces and interactive single-page applications."
        },
        "Backend Developer": {
            "critical_skills": ["Node.js", "Express", "Python", "SQL", "PostgreSQL", "MongoDB", "REST API", "Git"],
            "optional_skills": ["Docker", "Redis", "Microservices", "GraphQL", "AWS", "Kafka"],
            "description": "Engineers high-throughput server architecture, database schemas, authentication systems, and APIs."
        },
        "Full Stack Developer": {
            "critical_skills": ["JavaScript", "React", "Node.js", "Python", "SQL", "HTML5", "CSS3", "Git", "REST API"],
            "optional_skills": ["TypeScript", "Docker", "MongoDB", "AWS", "Tailwind", "PostgreSQL"],
            "description": "Handles complete web application development lifecycle across frontend UI and backend services."
        },
        "Data Analyst": {
            "critical_skills": ["Python", "SQL", "Pandas", "NumPy", "Matplotlib", "Seaborn", "Excel", "Data Visualization"],
            "optional_skills": ["Power BI", "Tableau", "R", "Statistics", "Scikit-Learn", "BigQuery"],
            "description": "Transforms raw structured data into actionable business intelligence through statistical modeling and charts."
        },
        "Machine Learning Engineer": {
            "critical_skills": ["Python", "Scikit-Learn", "TensorFlow", "PyTorch", "Pandas", "NumPy", "SQL", "Machine Learning"],
            "optional_skills": ["Deep Learning", "OpenCV", "NLTK", "Docker", "MLflow", "Keras", "GCP"],
            "description": "Designs, trains, deploys, and monitors predictive machine learning models and deep neural networks."
        },
        "AI Engineer": {
            "critical_skills": ["Python", "PyTorch", "Transformers", "LLM", "RAG", "Generative AI", "LangChain", "OpenAI API"],
            "optional_skills": ["Vector Databases", "FastAPI", "Docker", "NLTK", "Computer Vision", "HuggingFace"],
            "description": "Integrates Generative AI models, Large Language Models (LLMs), RAG pipelines, and intelligent agents into products."
        },
        "Cybersecurity Analyst": {
            "critical_skills": ["Linux", "Networking", "Python", "Bash", "Security", "Wireshark", "Firewalls"],
            "optional_skills": ["Ethical Hacking", "Metasploit", "SIEM", "Cryptography", "Identity Access Management"],
            "description": "Monitors, detects, and protects organization infrastructure against cyber threats and vulnerabilities."
        },
        "Cloud Engineer": {
            "critical_skills": ["AWS", "Azure", "GCP", "Linux", "Docker", "Terraform", "Networking", "Cloud Computing"],
            "optional_skills": ["Kubernetes", "Ansible", "Python", "CI/CD", "Bash", "Cloud Security"],
            "description": "Architects, deploys, and manages scalable cloud infrastructure and serverless services."
        },
        "DevOps Engineer": {
            "critical_skills": ["Docker", "Kubernetes", "Jenkins", "Terraform", "Git", "Linux", "CI/CD", "Bash"],
            "optional_skills": ["AWS", "Ansible", "Prometheus", "Grafana", "Python", "System Administration"],
            "description": "Automates software build pipelines, infrastructure provisioning, container orchestration, and monitoring."
        }
    }

    # Curated Project Catalog per Role
    PROJECT_CATALOG = {
        "Python Developer": [
            {
                "title": "CareerSense AI & ATS Optimizer",
                "difficulty": "Intermediate",
                "technologies": ["Python", "Streamlit", "SQLite", "Google Gemini API", "NLTK", "Plotly"],
                "description": "Full-stack web application that parses resumes, calculates ATS scores, and provides Gemini AI feedback.",
                "outcomes": "Mastery of Streamlit, file parsing, SQLite CRUD, AI LLM integration, and chart rendering.",
                "github_idea": "Build a modular CLI & web application with PDF export capabilities."
            },
            {
                "title": "Automated REST API Web Scraper & Dashboard",
                "difficulty": "Beginner",
                "technologies": ["Python", "FastAPI", "BeautifulSoup", "Pandas", "SQLite"],
                "description": "Scrapes dynamic e-commerce data and exposes automated REST endpoints with pandas analysis.",
                "outcomes": "Gain hands-on experience with FastAPI endpoints, Web Scraping, and SQL storage.",
                "github_idea": "Implement automated daily cron background tasks and JSON caching."
            },
            {
                "title": "Real-Time Stock Portfolio Performance Tracker",
                "difficulty": "Intermediate",
                "technologies": ["Python", "Django", "PostgreSQL", "yfinance", "Chart.js"],
                "description": "Tracks stock market investments with real-time price updates and profit/loss breakdown.",
                "outcomes": "Learn Django ORM, relational database schema design, and financial data processing.",
                "github_idea": "Add email alerts for stock threshold changes."
            },
            {
                "title": "Microservices Task Queue System",
                "difficulty": "Advanced",
                "technologies": ["Python", "Celery", "Redis", "Docker", "RabbitMQ"],
                "description": "Distributed background job processing pipeline for asynchronous image rendering and email delivery.",
                "outcomes": "Understand asynchronous task queues, Redis caching, and Docker container orchestration.",
                "github_idea": "Deploy multi-worker Docker compose file with Redis monitoring."
            },
            {
                "title": "Smart File Organizer & Content Classifier",
                "difficulty": "Beginner",
                "technologies": ["Python", "OS", "Shutil", "Regex", "Pickle"],
                "description": "CLI automation tool that categorizes desktop files into subdirectories based on metadata and content.",
                "outcomes": "Master Python standard file management, regular expressions, and CLI tool building.",
                "github_idea": "Publish as a pip package on PyPI."
            }
        ],
        "Software Engineer": [
            {
                "title": "Distributed In-Memory Key-Value Store",
                "difficulty": "Advanced",
                "technologies": ["Python / C++", "Socket Programming", "Multithreading", "Data Structures"],
                "description": "Implements a lightweight Redis clone supporting GET/SET commands, TTL expiration, and persistence.",
                "outcomes": "Master TCP sockets, thread locks, LRU cache eviction algorithms, and binary serialization.",
                "github_idea": "Benchmarking script comparing throughput against standard databases."
            },
            {
                "title": "Custom Programming Language Interpreter",
                "difficulty": "Advanced",
                "technologies": ["Python", "Lexer", "Parser", "Abstract Syntax Tree (AST)"],
                "description": "Parses custom code syntax into an AST tree and executes mathematical and variable logic.",
                "outcomes": "Deep understanding of compiler design, tokenization, recursion, and stack evaluation.",
                "github_idea": "Include REPL command line console."
            },
            {
                "title": "Collaborative Real-Time Code Editor",
                "difficulty": "Intermediate",
                "technologies": ["Node.js", "WebSockets", "React", "Monaco Editor", "Docker"],
                "description": "Browser-based code editor with live pair-programming synchronization and containerized code execution.",
                "outcomes": "Learn WebSocket event handling, operational transformation, and remote code execution safety.",
                "github_idea": "Add multi-language code runner using isolated Docker containers."
            },
            {
                "title": "Graph Algorithm Pathfinding Visualizer",
                "difficulty": "Intermediate",
                "technologies": ["JavaScript / Python", "React", "Pygame", "Data Structures"],
                "description": "Interactive visualizer comparing Dijkstra, A* Search, BFS, and DFS pathfinding algorithms.",
                "outcomes": "Master graph traversal data structures, grid representations, and state animation.",
                "github_idea": "Include maze generation algorithms (Prim's / Recursive Division)."
            },
            {
                "title": "High-Performance URL Shortener Service",
                "difficulty": "Beginner",
                "technologies": ["Python", "Flask", "Redis", "SQLite", "Base62 Encoding"],
                "description": "Shortens long URLs using Base62 hash encoding with analytics tracking click counts and IP locations.",
                "outcomes": "Understand hashing algorithms, URL redirection, and caching layers.",
                "github_idea": "Include custom slug alias support and QR code generator."
            }
        ]
    }

    # Curated Certification Matrix
    CERTIFICATIONS = {
        "Infosys Springboard": [
            {"title": "Infosys Springboard - Programming Fundamentals using Python", "provider": "Infosys Springboard", "level": "Beginner"},
            {"title": "Infosys Springboard - Full Stack Web Development", "provider": "Infosys Springboard", "level": "Intermediate"},
            {"title": "Infosys Springboard - Artificial Intelligence & Machine Learning", "provider": "Infosys Springboard", "level": "Intermediate"}
        ],
        "Global Industry Certifications": [
            {"title": "AWS Certified Cloud Practitioner (CLF-C02)", "provider": "Amazon Web Services", "level": "Beginner"},
            {"title": "Google Associate Cloud Engineer", "provider": "Google Cloud", "level": "Intermediate"},
            {"title": "Microsoft Certified: Azure Fundamentals (AZ-900)", "provider": "Microsoft", "level": "Beginner"},
            {"title": "Oracle Certified Associate - Java SE Programmer", "provider": "Oracle", "level": "Intermediate"},
            {"title": "IBM Data Science Professional Certificate", "provider": "IBM / Coursera", "level": "Intermediate"},
            {"title": "NPTEL Online Certification - Data Structures & Algorithms", "provider": "NPTEL / IIT", "level": "Intermediate"}
        ]
    }

    def predict_job_roles(self, user_skills: List[str]) -> List[Dict[str, Any]]:
        """
        Evaluate candidate skills against all role benchmark profiles.
        Returns sorted list of predicted job roles with match confidence %.
        """
        user_skills_lower = set(s.lower() for s in user_skills)
        predictions = []

        for role_name, profile in self.ROLE_PROFILES.items():
            critical = profile["critical_skills"]
            optional = profile["optional_skills"]

            critical_matches = sum(1 for s in critical if s.lower() in user_skills_lower)
            optional_matches = sum(1 for s in optional if s.lower() in user_skills_lower)

            total_critical = len(critical)
            total_optional = len(optional)

            # Score calculation
            crit_pct = (critical_matches / total_critical) * 0.75
            opt_pct = (optional_matches / total_optional) * 0.25 if total_optional > 0 else 0
            
            confidence = min(round((crit_pct + opt_pct) * 100, 1), 100.0)

            # Base baseline if user skills match general domain
            if confidence == 0 and len(user_skills) > 0:
                confidence = 25.0

            predictions.append({
                "role": role_name,
                "confidence": confidence,
                "description": profile["description"],
                "matched_critical_count": critical_matches,
                "total_critical_count": total_critical
            })

        # Sort by confidence descending
        predictions.sort(key=lambda x: x["confidence"], reverse=True)
        return predictions

    def get_missing_skills(self, user_skills: List[str], target_role: str) -> Dict[str, List[str]]:
        """Identify missing critical and optional skills for the target job role."""
        user_skills_lower = set(s.lower() for s in user_skills)
        profile = self.ROLE_PROFILES.get(target_role, self.ROLE_PROFILES["Software Engineer"])

        missing_critical = [s for s in profile["critical_skills"] if s.lower() not in user_skills_lower]
        missing_optional = [s for s in profile["optional_skills"] if s.lower() not in user_skills_lower]
        matched_skills = [s for s in profile["critical_skills"] + profile["optional_skills"] if s.lower() in user_skills_lower]

        return {
            "missing_critical": missing_critical,
            "missing_optional": missing_optional,
            "matched_role_skills": list(set(matched_skills))
        }

    def get_project_recommendations(self, target_role: str) -> List[Dict[str, Any]]:
        """Retrieve 5 personalized project ideas for the specified target role."""
        if target_role in self.PROJECT_CATALOG:
            return self.PROJECT_CATALOG[target_role]
        
        # Generic engineering project recommendations if custom role
        return self.PROJECT_CATALOG["Software Engineer"]

    def get_certification_recommendations(self, target_role: str) -> List[Dict[str, str]]:
        """Retrieve curated certification suggestions including Infosys Springboard courses."""
        recommendations = []

        # Always recommend relevant Infosys Springboard certificate
        recommendations.append({
            "title": f"Infosys Springboard - Advanced {target_role} Learning Path",
            "provider": "Infosys Springboard",
            "level": "Intermediate",
            "link": "https://springboard.infosys.com/"
        })

        for cat, list_certs in self.CERTIFICATIONS.items():
            for cert in list_certs:
                recommendations.append({
                    "title": cert["title"],
                    "provider": cert["provider"],
                    "level": cert["level"],
                    "link": "https://springboard.infosys.com/" if cert["provider"] == "Infosys Springboard" else "https://coursera.org"
                })

        return recommendations[:6]


if __name__ == "__main__":
    recommender = Recommender()
    print("Recommender initialized successfully.")
