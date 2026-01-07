# Two-Table Scraping Models - Pydantic v2 Optimized Architecture
# EMD Compliance: ≤80 lines, Two-phase scraping for 80-90% speedup
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
import hashlib


class JobUrlModel(BaseModel):
    """Table 1: Lightweight URL collection for fast scraping
    
    Fields: job_id, platform, input_role, actual_role, url
    Purpose: Store job URLs quickly without full detail scraping
    Performance: 10-100x faster than full scraping
    """
    model_config = ConfigDict(str_strip_whitespace=True)
    
    job_id: str = Field(..., description="Primary key: platform_url_hash")
    platform: str = Field(..., description="Source platform (Naukri/Indeed)")
    input_role: str = Field(..., description="Normalized user input (e.g., ai_engineer)")
    actual_role: str = Field(..., description="Scraped job title as-is")
    url: str = Field(..., description="Job posting URL (unique per platform)")
    
    @staticmethod
    def normalize_role(role: str) -> str:
        """Normalize role: 'AI Engineer' -> 'ai_engineer'"""
        return role.lower().strip().replace(" ", "_").replace("-", "_")
    
    @staticmethod
    def generate_job_id(platform: str, url: str) -> str:
        """Generate unique job_id from platform and URL"""
        content = f"{platform.lower()}_{url}"
        return hashlib.md5(content.encode()).hexdigest()[:16]


class JobDetailModel(BaseModel):
    """Table 2: Full job details for collected URLs
    
    Fields: job_id, platform, actual_role, url, job_description, 
            skills, company_name, country, location, search_term, posted_date, scraped_at,
            is_remote, job_level, job_function, company_industry, salary fields, job_type, etc.
    Purpose: Store complete job information after URL collection
    Query: Only scrape URLs not in this table (deduplication)
    """
    model_config = ConfigDict(str_strip_whitespace=True)
    
    job_id: str = Field(..., description="Foreign key to job_urls.job_id")
    platform: str = Field(..., description="Source platform (Indeed/LinkedIn)")
    actual_role: str = Field(..., description="Job title from scraping")
    url: str = Field(..., description="Job posting URL")
    job_description: str = Field(default="", description="Full job description text")
    skills: str = Field(default="", description="Comma-separated skills list (extracted)")
    company_name: str = Field(default="", description="Company name")
    country: str = Field(default="", description="Country where job is located")
    location: str = Field(default="", description="City/region location")
    search_term: str = Field(default="", description="Search term used to find this job")
    posted_date: datetime | None = Field(None, description="Job posting date")
    scraped_at: datetime = Field(default_factory=datetime.now, description="Scrape timestamp")
    
    # Remote/Location fields
    is_remote: bool | None = Field(None, description="Whether job is remote")
    
    # Job metadata from JobSpy (LinkedIn & Indeed specific)
    job_level: str = Field(default="", description="Job seniority level (e.g., Entry, Mid-Senior)")
    job_function: str = Field(default="", description="Job function/category")
    job_type: str = Field(default="", description="Employment type: fulltime, parttime, contract, internship")
    
    # Company fields
    company_industry: str = Field(default="", description="Company industry (LinkedIn & Indeed)")
    company_url: str = Field(default="", description="Direct company application URL")
    company_num_employees: str = Field(default="", description="Company size (e.g., '1001-5000')")
    
    # Filter tracking (which keywords matched)
    filter_tier1_keywords: str = Field(default="", description="Comma-separated TIER1 keywords that matched title")
    filter_tier2_keywords: str = Field(default="", description="Comma-separated TIER2 keywords that matched description")
