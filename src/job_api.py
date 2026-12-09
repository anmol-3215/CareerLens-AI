"""
Job Search & Recommendation Engine for SIH CareerLens AI.
Supports live job fetching via Apify Client and high-quality curated fallback datasets.
"""

import os
import re
import hashlib
import logging
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from dotenv import load_dotenv

load_dotenv()

@dataclass
class JobListing:
    id: str
    title: str
    company: str
    location: str
    employment_type: str  # Full-time, Internship, Contract, Remote
    experience_level: str  # Entry, Mid, Senior, Lead
    salary_range: str
    posted_date: str
    description: str
    requirements: List[str]
    skills: List[str]
    apply_url: str
    source: str = "Aggregated"
    match_score: Optional[int] = None

# Curated benchmark dataset of diverse tech & professional roles
BENCHMARK_JOBS: List[Dict[str, Any]] = [
    {
        "id": "job-001",
        "title": "Junior Python / AI Developer",
        "company": "NextGen Innovations",
        "location": "Bengaluru, India (Hybrid)",
        "employment_type": "Full-time",
        "experience_level": "Entry",
        "salary_range": "₹6,00,000 - ₹9,50,000 / yr",
        "posted_date": "2 days ago",
        "description": "Looking for an energetic Junior Python / AI Developer to build generative AI applications, automate pipelines with LangChain/Gemini, and develop robust REST APIs.",
        "requirements": [
            "Strong foundation in Python programming and OOP concepts",
            "Familiarity with REST APIs, FastAPI or Flask",
            "Basic understanding of LLMs, Prompt Engineering, and Gemini/OpenAI APIs",
            "Familiarity with Git and basic Docker workflows"
        ],
        "skills": ["python", "generative ai", "fastapi", "git", "rest api", "docker", "llm"],
        "apply_url": "https://www.linkedin.com/jobs/search/?keywords=Python+AI+Developer",
        "source": "LinkedIn Jobs"
    },
    {
        "id": "job-002",
        "title": "Associate Full Stack Web Developer",
        "company": "CloudForge Tech",
        "location": "Noida / Delhi NCR (On-site)",
        "employment_type": "Full-time",
        "experience_level": "Entry",
        "salary_range": "₹5,00,000 - ₹8,00,000 / yr",
        "posted_date": "1 day ago",
        "description": "Join our fast-growing web team building cloud-native portals. You will craft responsive user interfaces in React/TypeScript and backends in Node.js or Python.",
        "requirements": [
            "Proficient in JavaScript/TypeScript, React, HTML5, and CSS3",
            "Experience working with RESTful APIs and SQL/NoSQL databases",
            "Eagerness to learn modern state management and cloud deployments"
        ],
        "skills": ["react", "javascript", "typescript", "html", "css", "node.js", "sql", "git"],
        "apply_url": "https://www.naukri.com/full-stack-developer-jobs",
        "source": "Naukri.com"
    },
    {
        "id": "job-003",
        "title": "Machine Learning Engineer (NLP & GenAI)",
        "company": "DeepMind Cognitive Labs",
        "location": "Remote (India)",
        "employment_type": "Full-time",
        "experience_level": "Mid",
        "salary_range": "₹14,00,000 - ₹22,00,000 / yr",
        "posted_date": "3 days ago",
        "description": "Design and fine-tune transformer models, RAG pipelines, and vector database embeddings for enterprise document analytics and conversational AI agents.",
        "requirements": [
            "B.Tech/M.Tech in CS, AI, or equivalent with 2+ years of ML experience",
            "Deep expertise in PyTorch or TensorFlow, Hugging Face Transformers",
            "Experience building RAG systems with LangChain, ChromaDB or FAISS",
            "Hands-on experience deploying models with FastAPI or Triton Server"
        ],
        "skills": ["python", "pytorch", "transformers", "nlp", "rag", "vector databases", "fastapi", "docker"],
        "apply_url": "https://www.linkedin.com/jobs/search/?keywords=Machine+Learning+Engineer",
        "source": "LinkedIn Jobs"
    },
    {
        "id": "job-004",
        "title": "Data Analyst / BI Specialist",
        "company": "FinMetrics Analytics",
        "location": "Mumbai, India (Hybrid)",
        "employment_type": "Full-time",
        "experience_level": "Entry",
        "salary_range": "₹5,50,000 - ₹8,50,000 / yr",
        "posted_date": "Just now",
        "description": "Transform structured and unstructured financial data into actionable executive dashboards. Collaborate with business heads to deliver data-driven business insights.",
        "requirements": [
            "Proficient in SQL for data querying and transformation",
            "Hands-on experience with Power BI, Tableau, or Streamlit",
            "Strong command of Python (Pandas, NumPy, Matplotlib)",
            "Solid understanding of statistical analysis and business metrics"
        ],
        "skills": ["sql", "python", "pandas", "power bi", "tableau", "data analysis", "statistics"],
        "apply_url": "https://www.indeed.com/q-Data-Analyst-jobs.html",
        "source": "Indeed"
    },
    {
        "id": "job-005",
        "title": "Cloud DevOps & SRE Engineer",
        "company": "HyperScale Networks",
        "location": "Hyderabad, India (Hybrid)",
        "employment_type": "Full-time",
        "experience_level": "Mid",
        "salary_range": "₹12,00,000 - ₹18,00,000 / yr",
        "posted_date": "4 days ago",
        "description": "Automate cloud infrastructure, manage Kubernetes clusters, build CI/CD pipelines, and ensure 99.99% uptime for multi-region microservices.",
        "requirements": [
            "Hands-on experience with AWS, Azure, or GCP cloud platforms",
            "Expertise in Docker containerization and Kubernetes orchestration",
            "Infrastructure as Code using Terraform or Ansible",
            "CI/CD pipeline automation with GitHub Actions or Jenkins"
        ],
        "skills": ["aws", "docker", "kubernetes", "terraform", "ci/cd", "linux", "python", "bash"],
        "apply_url": "https://www.linkedin.com/jobs/search/?keywords=DevOps+Engineer",
        "source": "LinkedIn Jobs"
    },
    {
        "id": "job-006",
        "title": "Cybersecurity Analyst & SOC Specialist",
        "company": "SecureNet Defense Systems",
        "location": "Pune, India (On-site)",
        "employment_type": "Full-time",
        "experience_level": "Entry",
        "salary_range": "₹6,00,000 - ₹10,00,000 / yr",
        "posted_date": "5 days ago",
        "description": "Monitor security alerts, conduct threat vulnerability assessments, perform penetration testing, and maintain compliance standards across network systems.",
        "requirements": [
            "Understanding of network protocols (TCP/IP, DNS, HTTP/S)",
            "Familiarity with SIEM tools (Splunk, Elastic SIEM, or QRadar)",
            "Knowledge of OWASP Top 10 vulnerabilities and ethical hacking concepts",
            "Certifications like CEH, CompTIA Security+, or CCNA are a plus"
        ],
        "skills": ["cybersecurity", "networking", "siem", "penetration testing", "linux", "vulnerability assessment"],
        "apply_url": "https://www.naukri.com/cybersecurity-jobs",
        "source": "Naukri.com"
    },
    {
        "id": "job-007",
        "title": "Frontend Engineer (React / Next.js)",
        "company": "PixelCraft Studios",
        "location": "Remote (India)",
        "employment_type": "Full-time",
        "experience_level": "Mid",
        "salary_range": "₹10,00,000 - ₹16,00,000 / yr",
        "posted_date": "1 day ago",
        "description": "Build high-speed, pixel-perfect user experiences for our flagship web platforms using Next.js 14, Tailwind CSS, and Framer Motion.",
        "requirements": [
            "Deep proficiency in React, TypeScript, Next.js, and modern CSS",
            "Experience with state management (Zustand or Redux Toolkit)",
            "Obsession with web vitals, accessibility, and micro-interactions"
        ],
        "skills": ["react", "next.js", "typescript", "tailwind css", "javascript", "html", "css", "git"],
        "apply_url": "https://www.linkedin.com/jobs/search/?keywords=Frontend+Developer",
        "source": "LinkedIn Jobs"
    },
    {
        "id": "job-008",
        "title": "Backend Systems Engineer (Golang / Python)",
        "company": "Velocity FinTech",
        "location": "Bengaluru, India (Hybrid)",
        "employment_type": "Full-time",
        "experience_level": "Mid",
        "salary_range": "₹15,00,000 - ₹24,00,000 / yr",
        "posted_date": "2 days ago",
        "description": "Architect high-throughput payment processing microservices capable of handling 50,000+ transactions per second with sub-50ms latency.",
        "requirements": [
            "Strong backend development in Go or Python",
            "Experience with Kafka, RabbitMQ, or Redis pub/sub messaging",
            "Proficient in PostgreSQL database tuning and indexing",
            "Microservice architecture, gRPC, and distributed systems"
        ],
        "skills": ["python", "go", "postgresql", "redis", "kafka", "microservices", "docker", "grpc"],
        "apply_url": "https://www.linkedin.com/jobs/search/?keywords=Backend+Engineer",
        "source": "LinkedIn Jobs"
    }
]


class JobSearchService:
    def __init__(self, apify_token: Optional[str] = None):
        self.apify_token = apify_token or os.getenv("APIFY_API_TOKEN")
        self.apify_client = None
        if self.apify_token:
            try:
                from apify_client import ApifyClient
                self.apify_client = ApifyClient(self.apify_token)
            except Exception as e:
                logging.getLogger(__name__).warning("Apify client initialization failed: %s", e)

    def search_jobs(
        self,
        query: str = "",
        location: str = "",
        experience: str = "All",
        skills: Optional[List[str]] = None,
        remote_only: bool = False
    ) -> List[JobListing]:
        """
        Search jobs based on role query, location, experience, and candidate skills.
        """
        results: List[JobListing] = []
        query_terms = [term.lower() for term in re.findall(r"[\w+#.]+", query) if len(term) > 1]
        requested_location = location.strip().lower()
        candidate_skills = [skill.strip().lower() for skill in (skills or []) if skill.strip()]

        def matches_filters(job: JobListing) -> bool:
            if experience != "All" and job.experience_level.lower() != experience.lower():
                return False
            job_location = job.location.lower()
            if remote_only and "remote" not in job_location:
                return False
            if requested_location:
                if requested_location == "remote":
                    if "remote" not in job_location:
                        return False
                elif requested_location not in job_location:
                    return False
            if query_terms:
                haystack = f"{job.title} {job.company} {' '.join(job.skills)} {job.description}".lower()
                if not any(term in haystack for term in query_terms):
                    return False
            return True

        # If apify client is active and configured, query Apify actor (with graceful fallback)
        if self.apify_client and query:
            try:
                apify_jobs = self._fetch_from_apify(query, location)
                results.extend(job for job in apify_jobs if matches_filters(job))
            except Exception as e:
                logging.getLogger(__name__).warning("Apify fetch failed; using curated listings: %s", e)

        # Always incorporate matching benchmark listings
        for job_data in BENCHMARK_JOBS:
            listing = JobListing(
                id=job_data["id"],
                title=job_data["title"],
                company=job_data["company"],
                location=job_data["location"],
                employment_type=job_data["employment_type"],
                experience_level=job_data["experience_level"],
                salary_range=job_data["salary_range"],
                posted_date=job_data["posted_date"],
                description=job_data["description"],
                requirements=job_data["requirements"],
                skills=job_data["skills"],
                apply_url=job_data["apply_url"],
                source=job_data["source"]
            )
            if matches_filters(listing):
                results.append(listing)

        # Keep live results first and avoid duplicates when a listing appears in
        # both the live source and the curated demonstration catalogue.
        unique_results: Dict[str, JobListing] = {}
        for job in results:
            stable_id = job.id or hashlib.sha1(
                f"{job.title}|{job.company}|{job.location}".encode("utf-8")
            ).hexdigest()[:12]
            unique_results.setdefault(stable_id, job)
        results = list(unique_results.values())

        # Calculate match scores if candidate skills are provided
        if candidate_skills:
            for job in results:
                job.match_score = self.compute_match_score(job, candidate_skills)
            # Sort by match score descending
            results.sort(key=lambda j: j.match_score or 0, reverse=True)

        return results

    def compute_match_score(self, job: JobListing, candidate_skills: List[str]) -> int:
        """
        Calculates a 0-100% compatibility score based on keyword overlap and requirement matches.
        """
        if not candidate_skills:
            return 0

        job_skills = set(s.lower() for s in job.skills)
        if not job_skills:
            return 0

        candidate_set = set(candidate_skills)
        overlap = job_skills.intersection(candidate_set)

        # Partial matching (e.g. 'python 3' matches 'python')
        partial_matches = 0
        for js in job_skills:
            if js not in overlap:
                for cs in candidate_set:
                    if js in cs or cs in js:
                        partial_matches += 1
                        break

        total_matches = len(overlap) + (partial_matches * 0.5)
        raw_ratio = total_matches / max(len(job_skills), 1)

        # A direct overlap percentage is interpretable and avoids an inflated
        # baseline that could be mistaken for an AI-generated compatibility score.
        return min(max(round(raw_ratio * 100), 0), 100)

    def _fetch_from_apify(self, query: str, location: str) -> List[JobListing]:
        """
        Fetches live jobs using Apify Google Jobs scraper actor if available.
        """
        if not self.apify_client:
            return []

        try:
            run_input = {
                "query": query,
                "location": location or "India",
                "num_results": 5,
                "max_pagination": 1,
            }
            # Run the actor and wait for it to finish
            run = self.apify_client.actor("johnvc/Google-Jobs-Scraper").call(run_input=run_input)
            # apify-client 3 returns a model here; older versions return a dict.
            dataset_id = run["defaultDatasetId"] if isinstance(run, dict) else getattr(run, "default_dataset_id", None)
            if not dataset_id:
                return []
            items = list(self.apify_client.dataset(dataset_id).iterate_items())
            
            listings: List[JobListing] = []
            for idx, item in enumerate(items):
                title = item.get("title", query.title())
                company = item.get("company_name") or "Unknown company"
                listed_location = item.get("location") or location or "India"
                extensions = item.get("detected_extensions") or {}
                apply_options = item.get("apply_options") or []
                listings.append(JobListing(
                    id=f"apify-{hashlib.sha1(f'{title}|{company}|{listed_location}'.encode('utf-8')).hexdigest()[:12]}",
                    title=title,
                    company=company,
                    location=listed_location,
                    employment_type=extensions.get("schedule_type", "Full-time"),
                    experience_level="Mid",
                    salary_range=extensions.get("salary", "Competitive"),
                    posted_date=extensions.get("posted_at", "Recently"),
                    description=(item.get("description") or "")[:400],
                    requirements=["Refer to original listing"],
                    skills=[s.strip().lower() for s in query.split() if len(s.strip()) > 2],
                    apply_url=(apply_options[0].get("link") if apply_options else None)
                    or item.get("share_link", "https://google.com"),
                    source="Google Jobs (Live via Apify)"
                ))
            return listings
        except Exception:
            return []
