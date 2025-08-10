from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import os
import asyncio
from typing import Optional, List
import logging
from datetime import datetime
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="CrawlerFleet API",
    description="Scalable Web Scraping API",
    version="1.0.0"
)

# CORS configuration
origins = [
    "http://localhost:3000",
    "http://localhost:8080",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8080",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class ScrapeRequest(BaseModel):
    url: str
    selector: Optional[str] = None
    wait_time: Optional[int] = 5
    
class JobResponse(BaseModel):
    job_id: str
    status: str
    url: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    result: Optional[dict] = None

# In-memory storage for demo purposes
# In production, this would be stored in the database
jobs_storage = {}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "CrawlerFleet API",
        "version": "1.0.0"
    }

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "CrawlerFleet API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.post("/scrape", response_model=JobResponse)
async def create_scrape_job(request: ScrapeRequest, background_tasks: BackgroundTasks):
    """Create a new scraping job"""
    job_id = str(uuid.uuid4())
    
    # Create job record
    job = {
        "job_id": job_id,
        "status": "pending",
        "url": request.url,
        "selector": request.selector,
        "wait_time": request.wait_time,
        "created_at": datetime.utcnow(),
        "completed_at": None,
        "result": None
    }
    
    jobs_storage[job_id] = job
    
    # Add background task to process the job
    background_tasks.add_task(process_scrape_job, job_id)
    
    return JobResponse(**job)

@app.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job_status(job_id: str):
    """Get the status and results of a scraping job"""
    if job_id not in jobs_storage:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs_storage[job_id]
    return JobResponse(**job)

@app.get("/jobs", response_model=List[JobResponse])
async def list_jobs(limit: int = 10, offset: int = 0):
    """List all jobs with pagination"""
    all_jobs = list(jobs_storage.values())
    # Sort by creation time, newest first
    sorted_jobs = sorted(all_jobs, key=lambda x: x["created_at"], reverse=True)
    
    # Apply pagination
    paginated_jobs = sorted_jobs[offset:offset + limit]
    
    return [JobResponse(**job) for job in paginated_jobs]

@app.delete("/jobs/{job_id}")
async def delete_job(job_id: str):
    """Delete a scraping job"""
    if job_id not in jobs_storage:
        raise HTTPException(status_code=404, detail="Job not found")
    
    del jobs_storage[job_id]
    return {"message": f"Job {job_id} deleted successfully"}

async def process_scrape_job(job_id: str):
    """Background task to process scraping job"""
    try:
        job = jobs_storage[job_id]
        job["status"] = "processing"
        
        # Simulate scraping work
        await asyncio.sleep(2)  # Simulate processing time
        
        # Mock result - in production, this would call the actual scraper
        mock_result = {
            "title": f"Mock title for {job['url']}",
            "text": f"Mock scraped content from {job['url']}",
            "links": [
                f"{job['url']}/page1",
                f"{job['url']}/page2"
            ],
            "scraped_at": datetime.utcnow().isoformat()
        }
        
        job["status"] = "completed"
        job["completed_at"] = datetime.utcnow()
        job["result"] = mock_result
        
        logger.info(f"Job {job_id} completed successfully")
        
    except Exception as e:
        logger.error(f"Job {job_id} failed: {str(e)}")
        job["status"] = "failed"
        job["completed_at"] = datetime.utcnow()
        job["result"] = {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
