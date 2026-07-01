"""
TalentRank AI — Skill Taxonomy
================================
Canonical skill ontology with synonym/family mappings.
Used to expand JD skills and candidate skills for better semantic matching.
Prevents qualified candidates from being missed due to terminology differences.
"""
from typing import Dict, List, Set

# ---------------------------------------------------------------------------
# Primary Skill Families
# Each key is a canonical concept; values are synonyms/related skills.
# ---------------------------------------------------------------------------

SKILL_FAMILIES: Dict[str, List[str]] = {
    # Deep Learning / Neural Networks
    "deep learning": [
        "tensorflow", "pytorch", "keras", "neural networks", "cnn", "rnn",
        "lstm", "transformers", "deep neural network", "dnn", "bert", "gpt",
        "attention mechanism", "backpropagation", "gradient descent",
        "fine-tuning llms", "llm", "foundation models"
    ],

    # Machine Learning
    "machine learning": [
        "ml", "scikit-learn", "sklearn", "xgboost", "lightgbm", "catboost",
        "random forest", "gradient boosting", "svm", "support vector machine",
        "regression", "classification", "clustering", "k-means", "knn",
        "decision trees", "ensemble methods", "feature engineering",
        "model training", "hyperparameter tuning", "cross-validation",
        "statistical modeling", "predictive modeling"
    ],

    # Natural Language Processing
    "nlp": [
        "natural language processing", "text mining", "sentiment analysis",
        "named entity recognition", "ner", "text classification", "tokenization",
        "word embeddings", "word2vec", "glove", "fasttext", "spacy", "nltk",
        "huggingface", "transformers", "bert", "gpt", "llama", "speech recognition",
        "tts", "text-to-speech", "question answering", "summarization"
    ],

    # Computer Vision
    "computer vision": [
        "image processing", "object detection", "image classification",
        "semantic segmentation", "yolo", "resnet", "vgg", "efficientnet",
        "opencv", "pillow", "image recognition", "face detection",
        "generative adversarial network", "gans", "diffusion models",
        "stable diffusion", "image generation"
    ],

    # Data Science / Analytics
    "data science": [
        "data analysis", "data analytics", "exploratory data analysis", "eda",
        "statistical analysis", "hypothesis testing", "a/b testing",
        "pandas", "numpy", "matplotlib", "seaborn", "plotly", "jupyter",
        "r programming", "statistics", "probability", "bayesian"
    ],

    # MLOps / Model Deployment
    "mlops": [
        "model deployment", "model serving", "ml pipeline", "mlflow", "dvc",
        "kubeflow", "airflow", "bentoml", "torchserve", "triton",
        "weights & biases", "wandb", "experiment tracking", "model monitoring",
        "continuous training", "ci/cd for ml", "feature store"
    ],

    # Cloud Computing
    "cloud": [
        "aws", "azure", "gcp", "google cloud", "amazon web services",
        "ec2", "s3", "lambda", "sagemaker", "azure ml", "vertex ai",
        "cloud computing", "cloud infrastructure", "serverless"
    ],

    # DevOps / Infrastructure
    "devops": [
        "docker", "kubernetes", "k8s", "ci/cd", "jenkins", "github actions",
        "terraform", "ansible", "helm", "infrastructure as code", "iac",
        "microservices", "containerization", "orchestration", "gitops"
    ],

    # Data Engineering
    "data engineering": [
        "etl", "data pipelines", "apache spark", "spark", "pyspark",
        "apache kafka", "kafka", "apache airflow", "airflow", "dbt",
        "snowflake", "databricks", "apache beam", "flink", "hadoop",
        "data warehouse", "data lake", "data lakehouse", "redshift",
        "bigquery", "data modeling", "schema design"
    ],

    # Vector Databases / Embeddings
    "vector database": [
        "pinecone", "milvus", "weaviate", "chroma", "qdrant", "faiss",
        "vector search", "similarity search", "embeddings", "retrieval",
        "rag", "retrieval augmented generation", "semantic search"
    ],

    # Python Programming
    "python": [
        "python3", "flask", "fastapi", "django", "sqlalchemy", "pydantic",
        "asyncio", "multiprocessing", "pandas", "numpy", "scipy"
    ],

    # Software Engineering
    "software engineering": [
        "software development", "system design", "object oriented programming",
        "oop", "design patterns", "solid principles", "clean code",
        "api development", "rest api", "graphql", "microservices",
        "agile", "scrum", "test driven development", "tdd", "unit testing"
    ],

    # Databases
    "databases": [
        "sql", "mysql", "postgresql", "sqlite", "mongodb", "redis",
        "cassandra", "elasticsearch", "nosql", "relational database",
        "database design", "query optimization"
    ],

    # AI Engineering
    "ai engineering": [
        "ai engineer", "artificial intelligence", "ai development",
        "prompt engineering", "lora", "qlora", "peft", "rlhf",
        "model fine-tuning", "ai applications", "ai systems",
        "intelligent systems", "ai infrastructure"
    ],

    # Leadership / Management
    "leadership": [
        "team lead", "tech lead", "engineering manager", "people management",
        "mentoring", "team building", "project management", "stakeholder management",
        "cross-functional leadership", "technical leadership"
    ],
}

# ---------------------------------------------------------------------------
# Reverse Index: skill_name -> canonical_family
# ---------------------------------------------------------------------------

SKILL_TO_FAMILY: Dict[str, str] = {}
for family, synonyms in SKILL_FAMILIES.items():
    SKILL_TO_FAMILY[family] = family
    for syn in synonyms:
        SKILL_TO_FAMILY[syn.lower()] = family


def expand_skills(skills: List[str]) -> List[str]:
    """
    Expand a list of skills with their canonical family names and synonyms.

    Args:
        skills: List of skill names (lowercase).

    Returns:
        Deduplicated expanded list of skills + family concepts.
    """
    expanded: Set[str] = set()
    for skill in skills:
        skill_lower = skill.lower().strip()
        expanded.add(skill_lower)
        if skill_lower in SKILL_TO_FAMILY:
            family = SKILL_TO_FAMILY[skill_lower]
            expanded.add(family)
            # Add top 3 related synonyms for richer representation
            related = SKILL_FAMILIES.get(family, [])[:3]
            expanded.update(r.lower() for r in related)
    return list(expanded)


def get_skill_family(skill: str) -> str:
    """
    Get the canonical family name for a given skill.

    Args:
        skill: Skill name string.

    Returns:
        Canonical family name or the original skill if unmapped.
    """
    return SKILL_TO_FAMILY.get(skill.lower().strip(), skill.lower().strip())


def is_ai_skill(skill: str) -> bool:
    """
    Check if a skill belongs to an AI/ML-related family.

    Args:
        skill: Skill name string.

    Returns:
        True if AI-related, False otherwise.
    """
    ai_families = {
        "deep learning", "machine learning", "nlp", "computer vision",
        "data science", "mlops", "ai engineering", "vector database"
    }
    family = get_skill_family(skill)
    return family in ai_families


# ---------------------------------------------------------------------------
# JD-specific skill mapping helpers
# ---------------------------------------------------------------------------

# Skills commonly required in AI/ML roles
AI_CORE_SKILLS: Set[str] = {
    "python", "machine learning", "deep learning", "tensorflow", "pytorch",
    "nlp", "computer vision", "data science", "mlops", "ai engineering",
    "transformers", "bert", "llm", "fine-tuning llms", "scikit-learn",
    "feature engineering", "model deployment", "neural networks",
    "statistics", "data analysis"
}

# Skills commonly required in Data Engineering roles
DATA_ENGINEERING_SKILLS: Set[str] = {
    "apache spark", "kafka", "airflow", "dbt", "sql", "python",
    "data pipelines", "etl", "snowflake", "databricks", "data engineering"
}

# Skills commonly required in Backend/Software roles
BACKEND_SKILLS: Set[str] = {
    "python", "java", "golang", "rest api", "microservices", "docker",
    "kubernetes", "databases", "system design", "software engineering"
}
