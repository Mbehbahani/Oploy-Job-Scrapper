# Two-Table Schema - Optimized for URL Collection + Detail Scraping
# EMD Compliance: ≤80 lines, Two-phase scraping architecture
import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.db.connection import DatabaseConnection

logger = logging.getLogger(__name__)

class SchemaManager:
    """Manages two-table database schema for optimized scraping"""
    
    connection: "DatabaseConnection"
    
    def __init__(self, connection: "DatabaseConnection") -> None:
        self.connection = connection
    
    def create_job_urls_table(self) -> None:
        """Table 1: Lightweight URL collection with scraped tracking"""
        with self.connection.get_connection_context() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS job_urls (
                    job_id TEXT PRIMARY KEY,
                    platform TEXT NOT NULL,
                    input_role TEXT NOT NULL,
                    actual_role TEXT NOT NULL,
                    url TEXT NOT NULL,
                    scraped INTEGER DEFAULT 0,
                    UNIQUE(platform, url)
                )
            """)
            # Migration: Add scraped column to existing tables
            try:
                conn.execute("ALTER TABLE job_urls ADD COLUMN scraped INTEGER DEFAULT 0")
                logger.debug("Added 'scraped' column to existing job_urls table")
            except Exception:
                pass  # Column already exists
            conn.commit()
            logger.debug("Created/verified job_urls table with scraped tracking")
    
    def create_jobs_table(self) -> None:
        """Table 2: Full job details with foreign key"""
        with self.connection.get_connection_context() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    platform TEXT NOT NULL,
                    actual_role TEXT NOT NULL,
                    url TEXT NOT NULL UNIQUE,
                    job_description TEXT,
                    skills TEXT,
                    company_name TEXT,
                    country TEXT,
                    location TEXT,
                    search_term TEXT,
                    posted_date TEXT,
                    scraped_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    is_remote INTEGER,
                    job_level TEXT,
                    job_function TEXT,
                    job_type TEXT,
                    company_industry TEXT,
                    company_url TEXT,
                    company_num_employees TEXT,
                    filter_tier1_keywords TEXT,
                    filter_tier2_keywords TEXT,
                    FOREIGN KEY (job_id) REFERENCES job_urls(job_id)
                )
            """)
            # Migration: Add new columns to existing tables
            migration_columns = [
                ("country", "TEXT"), ("location", "TEXT"), ("search_term", "TEXT"),
                ("is_remote", "INTEGER"), ("job_level", "TEXT"), ("job_function", "TEXT"), ("company_industry", "TEXT"),
                ("company_url", "TEXT"),  # Direct application URL (company career page)
                # New columns for enhanced job data
                ("job_type", "TEXT"),  # fulltime, parttime, contract, internship
                ("company_num_employees", "TEXT"),  # Company size
                # Filter tracking columns
                ("filter_tier1_keywords", "TEXT"),  # Which TIER1 keywords matched
                ("filter_tier2_keywords", "TEXT"),  # Which TIER2 keywords matched
            ]
            for col, col_type in migration_columns:
                try:
                    conn.execute(f"ALTER TABLE jobs ADD COLUMN {col} {col_type}")
                    logger.debug(f"Added '{col}' column to existing jobs table")
                except Exception:
                    pass  # Column already exists
            conn.commit()
            logger.debug("Created/verified jobs table with all columns including salary and job metadata")
    
    def create_indexes(self) -> None:
        """Create indexes for fast querying and deduplication"""
        with self.connection.get_connection_context() as conn:
            conn.execute("CREATE INDEX IF NOT EXISTS idx_urls_platform_role ON job_urls(platform, input_role)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_urls_url ON job_urls(url)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_urls_scraped ON job_urls(scraped)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_jobs_platform ON jobs(platform)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_jobs_url ON jobs(url)")
            conn.commit()
            logger.debug("Created all indexes")
    
    def initialize_schema(self) -> None:
        """Initialize two-table schema with indexes"""
        self.create_job_urls_table()
        self.create_jobs_table()
        self.create_indexes()
        logger.debug("Two-table schema initialization complete")
