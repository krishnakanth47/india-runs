"""TalentRank AI — parser package."""
from parser.job_parser import JobParser, JobRequirements
from parser.skill_taxonomy import expand_skills, get_skill_family, is_ai_skill

__all__ = ["JobParser", "JobRequirements", "expand_skills", "get_skill_family", "is_ai_skill"]
