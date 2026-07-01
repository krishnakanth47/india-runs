"""
TalentRank AI — Main Ranking Pipeline
=======================================
CLI entry point for the hackathon submission.

Usage:
    python rank.py --candidates ./data/candidates.jsonl \
                   --jd ./data/job_description.docx \
                   --out ./output/submission.csv \
                   --config ./config/config.yaml

Reproduce command (matches submission_metadata_template.yaml):
    python rank.py --candidates ./data/candidates.jsonl --out ./output/submission.csv
"""
import argparse
import gc
import sys
import time
import traceback
from pathlib import Path
from typing import Dict, Any, List, Tuple

# ─── Import all modules ────────────────────────────────────────────────────
from utils.logger import get_logger
from utils.helpers import load_config
from parser.job_parser import JobParser
from retrieval.sparse_retriever import SparseRetriever
from semantic.semantic_matcher import SemanticMatcher
from career.career_analyzer import CareerAnalyzer
from experience.experience_analyzer import ExperienceAnalyzer
from education.education_analyzer import EducationAnalyzer
from behavior.behavioral_engine import BehavioralEngine
from validator.consistency_validator import ConsistencyValidator
from fraud_detection.honeypot_detector import HoneypotDetector
from ranking.hybrid_scorer import HybridScorer
from ranking.top_k_ranker import TopKRanker
from explainability.explanation_engine import ExplanationEngine
from output.submission_writer import SubmissionWriter

logger = get_logger(__name__)


# =============================================================================
# Pipeline
# =============================================================================

class TalentRankPipeline:
    """
    Full TalentRank AI pipeline orchestrator.

    Stages:
        0. Parse Job Description
        1. Stage 1 TF-IDF sparse retrieval (stream all ~100K candidates)
        2. Stage 2 Semantic + Intelligence scoring (Top-5K only)
        3. Hybrid weighted scoring
        4. Top-100 heap-based ranking
        5. Explainable AI reasoning generation
        6. CSV submission output
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = config_path
        self.config = load_config(config_path)
        self.top_k_final = self.config.get("retrieval", {}).get("stage2_top_k", 100)
        logger.info("TalentRank AI pipeline initialized.")

        # Instantiate all modules
        self.job_parser = JobParser(config_path)
        self.sparse_retriever = SparseRetriever(config_path)
        self.semantic_matcher = SemanticMatcher(config_path)
        self.career_analyzer = CareerAnalyzer(config_path)
        self.experience_analyzer = ExperienceAnalyzer(config_path)
        self.education_analyzer = EducationAnalyzer(config_path)
        self.behavioral_engine = BehavioralEngine(config_path)
        self.consistency_validator = ConsistencyValidator(config_path)
        self.honeypot_detector = HoneypotDetector(config_path)
        self.hybrid_scorer = HybridScorer(config_path)
        self.ranker = TopKRanker(top_k=100)
        self.explanation_engine = ExplanationEngine(config_path)

    def run(
        self,
        candidates_file: str,
        jd_file: str,
        output_file: str,
    ) -> str:
        """
        Execute the full ranking pipeline end-to-end.

        Args:
            candidates_file: Path to candidates.jsonl or .json
            jd_file: Path to job_description.docx or .txt
            output_file: Path for output submission.csv

        Returns:
            Path to the generated submission CSV.
        """
        pipeline_start = time.time()
        logger.info("=" * 60)
        logger.info("TalentRank AI — Starting Pipeline")
        logger.info("=" * 60)

        # ─── Stage 0: Parse Job Description ──────────────────────────────
        t0 = time.time()
        logger.info("Stage 0: Parsing Job Description...")
        jd = self.job_parser.parse_file(jd_file)
        logger.info(
            f"  JD parsed in {time.time()-t0:.1f}s → "
            f"Title: '{jd.title}', Skills: {len(jd.required_skills)}, "
            f"Exp: {jd.min_experience}-{jd.max_experience}yr"
        )

        # ─── Stage 1: Sparse TF-IDF Retrieval ────────────────────────────
        t1 = time.time()
        logger.info("Stage 1: Sparse TF-IDF retrieval (streaming all candidates)...")
        stage1_results = self.sparse_retriever.retrieve(
            jd_text=jd.jd_embedding_text + " " + " ".join(jd.required_skills),
            candidates_file=candidates_file,
        )
        # stage1_results: List[Tuple[float, str, Dict]]
        top5k_candidates = [r[2] for r in stage1_results]
        logger.info(
            f"  Stage 1 complete in {time.time()-t1:.1f}s → "
            f"{len(top5k_candidates)} candidates retained"
        )
        del stage1_results
        gc.collect()

        # ─── Stage 2: Semantic Embeddings ────────────────────────────────
        t2 = time.time()
        logger.info(f"Stage 2: Semantic embedding of {len(top5k_candidates)} candidates...")
        jd_embedding = self.semantic_matcher.encode_jd(jd.jd_embedding_text)
        semantic_scores = self.semantic_matcher.score_candidates(
            top5k_candidates, jd_embedding
        )
        logger.info(f"  Semantic scoring complete in {time.time()-t2:.1f}s")

        # ─── Stage 3: Intelligence Scoring ───────────────────────────────
        t3 = time.time()
        logger.info("Stage 3: Running all intelligence modules...")

        all_hybrid_scores = []
        candidates_by_id: Dict[str, Dict[str, Any]] = {}

        jd_industries = [jd.industry, "Technology", "IT Services", "AI/ML"]

        for idx, (candidate, sem_score) in enumerate(
            zip(top5k_candidates, semantic_scores)
        ):
            try:
                cid = candidate.get("candidate_id", f"UNKNOWN_{idx}")
                candidates_by_id[cid] = candidate

                # Run all scoring modules
                career_bd = self.career_analyzer.analyze(
                    candidate, jd.title, jd_industries
                )
                exp_bd = self.experience_analyzer.analyze(
                    candidate, jd.min_experience, jd.max_experience
                )
                edu_bd = self.education_analyzer.analyze(
                    candidate,
                    jd.education_level,
                    jd.education_field,
                    jd.certifications,
                )
                beh_bd = self.behavioral_engine.analyze(candidate)
                con_bd = self.consistency_validator.validate(candidate)
                fraud_result = self.honeypot_detector.detect(candidate)

                # Compute final hybrid score
                hs = self.hybrid_scorer.score_from_candidate(
                    candidate=candidate,
                    semantic_score=float(sem_score),
                    career_breakdown=career_bd,
                    experience_breakdown=exp_bd,
                    behavior_breakdown=beh_bd,
                    education_breakdown=edu_bd,
                    consistency_breakdown=con_bd,
                    fraud_result=fraud_result,
                )
                all_hybrid_scores.append(hs)

            except Exception as e:
                logger.warning(f"Error scoring candidate {idx}: {e}")
                continue

            if (idx + 1) % 1000 == 0:
                logger.info(f"  Scored {idx+1}/{len(top5k_candidates)} candidates...")

        logger.info(
            f"  Intelligence scoring complete in {time.time()-t3:.1f}s → "
            f"{len(all_hybrid_scores)} scored"
        )

        # ─── Stage 4: Top-100 Heap Ranking ───────────────────────────────
        t4 = time.time()
        logger.info("Stage 4: Selecting Top-100 via heap ranking...")
        self.ranker.reset()
        self.ranker.push_batch(all_hybrid_scores)
        ranked_top100 = self.ranker.get_ranked()
        logger.info(
            f"  Ranking complete in {time.time()-t4:.1f}s → "
            f"Top score: {ranked_top100[0].final_score:.4f}"
        )
        del all_hybrid_scores, top5k_candidates
        gc.collect()

        # ─── Stage 5: Explainable AI Reasoning ───────────────────────────
        t5 = time.time()
        logger.info("Stage 5: Generating explanations...")
        explanations = self.explanation_engine.generate_batch(
            ranked_scores=ranked_top100,
            candidates_by_id=candidates_by_id,
            jd_title=jd.title,
            jd_required_skills=jd.required_skills,
        )
        logger.info(f"  Explanations generated in {time.time()-t5:.1f}s")

        # ─── Stage 6: Write Submission ────────────────────────────────────
        t6 = time.time()
        logger.info(f"Stage 6: Writing submission to {output_file}...")
        writer = SubmissionWriter(output_path=output_file)
        out_path = writer.write(
            ranked_scores=ranked_top100,
            explanations=explanations,
            top_k=100,
        )
        writer.print_summary()
        logger.info(f"  Submission written in {time.time()-t6:.1f}s")

        total_time = time.time() - pipeline_start
        logger.info("=" * 60)
        logger.info(f"TalentRank AI COMPLETE — Total time: {total_time:.1f}s")
        logger.info(f"Output: {out_path}")
        logger.info("=" * 60)

        return out_path


# =============================================================================
# CLI Entry Point
# =============================================================================

def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="TalentRank AI — Explainable Hybrid AI Candidate Ranking Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python rank.py --candidates ./data/candidates.jsonl --out ./output/submission.csv
  python rank.py --candidates ./data/candidates.jsonl --jd ./data/job_description.docx --out ./output/submission.csv
  python rank.py --candidates ./data/sample_candidates.json --out ./output/test_submission.csv
        """
    )
    parser.add_argument(
        "--candidates",
        type=str,
        default="data/candidates.jsonl",
        help="Path to candidates JSONL or JSON file (default: data/candidates.jsonl)",
    )
    parser.add_argument(
        "--jd",
        type=str,
        default="data/job_description.docx",
        help="Path to job description DOCX or TXT file (default: data/job_description.docx)",
    )
    parser.add_argument(
        "--out",
        type=str,
        default="output/submission.csv",
        help="Output CSV path (default: output/submission.csv)",
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/config.yaml",
        help="Path to config.yaml (default: config/config.yaml)",
    )
    return parser.parse_args()


def main() -> int:
    """Main entry point. Returns exit code."""
    args = parse_args()

    # Validate inputs exist
    for arg_name, arg_val in [("--candidates", args.candidates), ("--jd", args.jd)]:
        if not Path(arg_val).exists():
            print(f"ERROR: File not found for {arg_name}: {arg_val}", file=sys.stderr)
            print(
                "\nMake sure you have placed the data files in the data/ directory.\n"
                "See data/README.md for instructions.",
                file=sys.stderr
            )
            return 1

    if not Path(args.config).exists():
        print(f"ERROR: Config not found: {args.config}", file=sys.stderr)
        return 1

    try:
        pipeline = TalentRankPipeline(config_path=args.config)
        out_path = pipeline.run(
            candidates_file=args.candidates,
            jd_file=args.jd,
            output_file=args.out,
        )
        print(f"\nSubmission ready: {out_path}")
        print("Run validation: python validate_submission.py output/submission.csv")
        return 0

    except KeyboardInterrupt:
        logger.warning("Pipeline interrupted by user.")
        return 130
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
