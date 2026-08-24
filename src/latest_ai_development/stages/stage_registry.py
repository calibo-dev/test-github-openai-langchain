from latest_ai_development.stages.researcher_stage import ResearcherStage
from latest_ai_development.stages.writer_stage import WriterStage


STAGE_REGISTRY = {
    "researcher": ResearcherStage,
    "writer": WriterStage,
}