"""
FastAPI application for X Algo Analyst.
Provides endpoints for post analysis and comparison with rate limiting.
"""

import os
import logging
from typing import List
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.models.post import Post, MediaType
from src.models.response import AnalysisResponse, ComparisonResponse
from src.agent.scorer import EngagementScorer
from src.agent.analyzer import PostAnalyzer
from src.agent.advisor import PostAdvisor
from src.utils.llm_client import LLMClient
from src.utils.rate_limiter import get_rate_limiter

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Global instances
llm_client = None
scorer = None
analyzer = None
advisor = None
rate_limiter = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup resources."""
    global llm_client, scorer, analyzer, advisor, rate_limiter

    logger.info("Initializing X Algo Analyst API...")

    # Initialize components
    try:
        llm_client = LLMClient()
        scorer = EngagementScorer(llm_client)
        analyzer = PostAnalyzer()
        advisor = PostAdvisor(llm_client)
        rate_limiter = get_rate_limiter()
        logger.info("All components initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize components: {e}")
        raise

    yield

    # Cleanup
    logger.info("Shutting down X Algo Analyst API")


# Create FastAPI app
app = FastAPI(
    title="X Algo Analyst API",
    description="AI-powered X (Twitter) post analyzer that predicts algorithmic performance",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Rate limiting middleware
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    """Apply rate limiting to all requests."""
    # Skip rate limiting for health check
    if request.url.path == "/health":
        return await call_next(request)

    # Get client IP
    client_ip = request.client.host

    # Check rate limit
    allowed, info = rate_limiter.check_rate_limit(client_ip)

    if not allowed:
        logger.warning(f"Rate limit exceeded for {client_ip}")
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={
                "error": "Rate limit exceeded",
                "message": f"You have exceeded the rate limit. Try again in {info['reset_minute'] - int(__import__('time').time())} seconds.",
                "limits": {
                    "per_minute": info["limit_minute"],
                    "per_hour": info["limit_hour"],
                },
                "remaining": {
                    "minute": info["remaining_minute"],
                    "hour": info["remaining_hour"],
                },
            },
            headers={
                "X-RateLimit-Limit-Minute": str(info["limit_minute"]),
                "X-RateLimit-Limit-Hour": str(info["limit_hour"]),
                "X-RateLimit-Remaining-Minute": str(info["remaining_minute"]),
                "X-RateLimit-Remaining-Hour": str(info["remaining_hour"]),
                "X-RateLimit-Reset-Minute": str(info["reset_minute"]),
                "X-RateLimit-Reset-Hour": str(info["reset_hour"]),
            },
        )

    # Record request
    rate_limiter.record_request(client_ip)

    # Process request
    response = await call_next(request)

    # Add rate limit headers to response
    response.headers["X-RateLimit-Limit-Minute"] = str(info["limit_minute"])
    response.headers["X-RateLimit-Limit-Hour"] = str(info["limit_hour"])
    response.headers["X-RateLimit-Remaining-Minute"] = str(info["remaining_minute"])
    response.headers["X-RateLimit-Remaining-Hour"] = str(info["remaining_hour"])

    return response


# Request/Response Models
class PostInput(BaseModel):
    """Input model for post analysis."""
    content: str = Field(
        ...,
        description="The text content of the post",
        min_length=1,
        max_length=25000,
    )
    media_type: MediaType = Field(
        default=MediaType.NONE,
        description="Type of media attached",
    )
    is_thread: bool = Field(
        default=False,
        description="Whether this is part of a thread",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "content": "Just launched a new AI tool that analyzes code quality! What do you think? 🚀",
                "media_type": "image",
                "is_thread": False,
            }
        }


class CompareInput(BaseModel):
    """Input model for comparing multiple posts."""
    posts: List[PostInput] = Field(
        ...,
        description="List of post variations to compare",
        min_length=2,
        max_length=5,
    )


# API Endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "X Algo Analyst API",
        "version": "1.0.0",
    }


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "X Algo Analyst API",
        "description": "AI-powered X (Twitter) post analyzer",
        "version": "1.0.0",
        "endpoints": {
            "POST /analyze": "Analyze a single post",
            "POST /compare": "Compare multiple post versions",
            "GET /health": "Health check",
        },
        "rate_limits": {
            "per_minute": rate_limiter.per_minute,
            "per_hour": rate_limiter.per_hour,
        },
    }


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_post(post_input: PostInput):
    """
    Analyze a single post and return algorithmic score with recommendations.

    This endpoint:
    1. Predicts engagement probabilities for all 18 X algorithm signals
    2. Calculates a weighted algorithmic score (0-100)
    3. Identifies strengths and weaknesses
    4. Provides 2-5 specific, actionable recommendations

    Rate limits apply: 10 requests/minute, 50 requests/hour (free tier)
    """
    try:
        logger.info(f"Analyzing post: {post_input.content[:50]}...")

        # Convert input to Post model
        post = Post(
            content=post_input.content,
            media_type=post_input.media_type,
            is_thread=post_input.is_thread,
        )

        # Step 1: Analyze post structure
        logger.debug("Running post analysis...")
        analysis = analyzer.analyze(post)

        # Step 2: Score engagement signals
        logger.debug("Scoring engagement probabilities...")
        predictions = scorer.score_post(post)

        # Step 3: Calculate weighted score
        score = scorer.calculate_weighted_score(predictions)
        grade = scorer.get_grade(score)

        logger.info(f"Post scored: {score}/100 ({grade})")

        # Step 4: Generate recommendations
        logger.debug("Generating recommendations...")
        recommendations = advisor.generate_recommendations(
            post, predictions, analysis, score
        )

        # Step 5: Format complete response
        response = advisor.format_response(
            post=post,
            score=score,
            grade=grade,
            predictions=predictions,
            analysis=analysis,
            recommendations=recommendations,
            provider_used="multi-provider",  # Could track actual provider used
        )

        logger.info("Analysis complete")
        return response

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Analysis failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Internal server error during analysis. Please try again.",
        )


@app.post("/compare", response_model=ComparisonResponse)
async def compare_posts(compare_input: CompareInput):
    """
    Compare multiple post versions and rank them by algorithmic score.

    Useful for A/B testing different post variations before publishing.
    Maximum 5 posts per comparison.

    Rate limits apply: 10 requests/minute, 50 requests/hour (free tier)
    """
    try:
        logger.info(f"Comparing {len(compare_input.posts)} post versions...")

        analyses = []
        scores = []

        # Analyze each post
        for idx, post_input in enumerate(compare_input.posts):
            logger.debug(f"Analyzing version {idx + 1}/{len(compare_input.posts)}")

            post = Post(
                content=post_input.content,
                media_type=post_input.media_type,
                is_thread=post_input.is_thread,
            )

            analysis = analyzer.analyze(post)
            predictions = scorer.score_post(post)
            score = scorer.calculate_weighted_score(predictions)
            grade = scorer.get_grade(score)

            recommendations = advisor.generate_recommendations(
                post, predictions, analysis, score
            )

            response = advisor.format_response(
                post=post,
                score=score,
                grade=grade,
                predictions=predictions,
                analysis=analysis,
                recommendations=recommendations,
                provider_used="multi-provider",
            )

            analyses.append(response)
            scores.append((score, idx))

        # Rank by score (descending)
        scores.sort(reverse=True, key=lambda x: x[0])
        ranking = [idx for _, idx in scores]

        # Generate recommendation
        best_idx = ranking[0]
        best_score = scores[0][0]
        recommendation = (
            f"Version {best_idx + 1} is recommended with a score of {best_score}/100. "
            f"It outperforms other versions in key engagement signals. "
            f"Review its specific recommendations for further optimization."
        )

        logger.info(f"Comparison complete. Best: Version {best_idx + 1} ({best_score}/100)")

        return ComparisonResponse(
            analyses=analyses,
            ranking=ranking,
            recommendation=recommendation,
        )

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Comparison failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Internal server error during comparison. Please try again.",
        )


@app.get("/stats")
async def get_stats(request: Request):
    """Get current rate limit stats for your IP."""
    client_ip = request.client.host
    stats = rate_limiter.get_stats(client_ip)

    return {
        "ip": client_ip,
        "usage": stats,
    }


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Custom HTTP exception handler."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Catch-all exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error. Please try again later."},
    )


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("API_PORT", 8000))
    host = os.getenv("API_HOST", "0.0.0.0")

    uvicorn.run(
        "src.api.main:app",
        host=host,
        port=port,
        reload=True,
        log_level=os.getenv("LOG_LEVEL", "info").lower(),
    )
