from fastapi import APIRouter

from app.api.v1.endpoints import assistant, auth, gamification, habits, hbsc, health, mood, social, stress

api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(mood.router, prefix="/mood", tags=["Mood"])
api_router.include_router(stress.router, prefix="/stress", tags=["Stress"])
api_router.include_router(habits.router, prefix="/habits", tags=["Habits"])
api_router.include_router(gamification.router, prefix="/gamification", tags=["Gamification"])
api_router.include_router(assistant.router, prefix="/assistant", tags=["Assistant"])
api_router.include_router(hbsc.router, prefix="/hbsc", tags=["HBSC"])
api_router.include_router(social.router, prefix="/social", tags=["Social"])

