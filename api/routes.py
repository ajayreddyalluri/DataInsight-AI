
from fastapi import APIRouter, HTTPException
from fastapi.encoders import jsonable_encoder

from api.schemas import AskRequest, AskResponse
from rag.sql_retriever import (
    get_station_averages,
    get_highest_daily_average,
    get_daily_trend,
)


router = APIRouter()


# --------------------------------------------------
# 1. AI QUESTION ANSWERING
# --------------------------------------------------

@router.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest):

    try:
        from rag.generator import generate_answer

        result = generate_answer(request.q)

        return AskResponse(
            answer=result["answer"],
            sources=result.get("sources", []),
            confidence=result.get("confidence", 0.0)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Question processing failed: {str(error)}"
        )


# --------------------------------------------------
# 2. DASHBOARD SUMMARY
# --------------------------------------------------

@router.get("/analytics/summary")
def analytics_summary():

    try:
        stations = get_station_averages()
        trend = get_daily_trend()

        total_measurements = int(
            stations["total_measurements"].sum()
        )

        if total_measurements > 0:
            overall_average = float(
                (
                    stations["weighted_avg_pm25"]
                    * stations["total_measurements"]
                ).sum() / total_measurements
            )
        else:
            overall_average = 0.0

        return {
            "total_stations": int(len(stations)),
            "days_of_data": int(len(trend)),
            "total_measurements": total_measurements,
            "overall_avg_pm25": round(overall_average, 2)
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Summary retrieval failed: {str(error)}"
        )


# --------------------------------------------------
# 3. STATION-WISE ANALYTICS
# --------------------------------------------------

@router.get("/analytics/stations")
def station_analytics():

    try:
        data = get_station_averages()

        return jsonable_encoder({
            "stations": data.to_dict(orient="records")
        })

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Station analytics failed: {str(error)}"
        )


# --------------------------------------------------
# 4. DAILY PM2.5 TREND
# --------------------------------------------------

@router.get("/analytics/trend")
def daily_trend():

    try:
        data = get_daily_trend()

        return jsonable_encoder({
            "trend": data.to_dict(orient="records")
        })

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Daily trend retrieval failed: {str(error)}"
        )


# --------------------------------------------------
# 5. HIGHEST DAILY PM2.5 RECORD
# --------------------------------------------------

@router.get("/analytics/highest-daily")
def highest_daily():

    try:
        data = get_highest_daily_average()

        return jsonable_encoder({
            "highest_daily": data.to_dict(orient="records")
        })

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Highest daily record retrieval failed: {str(error)}"
        )
