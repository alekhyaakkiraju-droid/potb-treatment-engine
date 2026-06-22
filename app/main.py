from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from app.governance import validate_recommendation, CDS_DISCLAIMER

app = FastAPI(title="treatment-engine")


class VariantInput(BaseModel):
    gene: str
    variant: str
    tier: Optional[str] = "Tier 2"


class RecommendationRequest(BaseModel):
    caseId: str
    variants: list[VariantInput]
    diagnosis: Optional[str] = None


class Recommendation(BaseModel):
    therapy: str
    confidence: float = Field(ge=0.0, le=1.0)
    evidenceLevel: str
    rationale: str
    fdaCdsExempt: bool = True


class RecommendationResponse(BaseModel):
    caseId: str
    recommendations: list[Recommendation]
    disclaimer: str
    governancePassed: bool


THERAPY_RULES = {
    "EGFR": [("Osimertinib", 0.92, "1", "EGFR sensitizing mutation — NCCN Category 1")],
    "BRCA1": [("Olaparib", 0.88, "1", "BRCA1 pathogenic — PARP inhibitor eligible")],
    "BRAF": [("Dabrafenib + Trametinib", 0.90, "1", "BRAF V600 — combination targeted therapy")],
    "KRAS": [("Sotorasib", 0.75, "2", "KRAS G12C — targeted agent")],
}


@app.get("/health")
def health():
    return {"status": "ok", "service": "treatment-engine"}


@app.post("/api/v1/recommendations", response_model=RecommendationResponse)
def recommend(req: RecommendationRequest):
    recs: list[Recommendation] = []
    for v in req.variants:
        rules = THERAPY_RULES.get(v.gene.upper(), [])
        for therapy, conf, level, rationale in rules:
            rec = Recommendation(
                therapy=therapy,
                confidence=conf,
                evidenceLevel=level,
                rationale=rationale,
            )
            recs.append(rec)

    if not recs:
        recs.append(Recommendation(
            therapy="Standard of care chemotherapy",
            confidence=0.55,
            evidenceLevel="3",
            rationale="No actionable variants identified — fallback SOC",
        ))

    passed, issues = validate_recommendation(recs)
    if not passed:
        raise HTTPException(422, detail={"governance": issues})

    return RecommendationResponse(
        caseId=req.caseId,
        recommendations=recs,
        disclaimer=CDS_DISCLAIMER,
        governancePassed=passed,
    )
