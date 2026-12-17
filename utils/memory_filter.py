import re
import math


# ==========================================
# CONFIGURATION
# ==========================================

MIN_RELEVANCE_SCORE = 0.25

MAX_RELEVANT_MEMORIES = 6


# ==========================================
# TECHNICAL KEYWORDS
# ==========================================

CATEGORY_KEYWORDS = {

    "Network": {
        "network", "dns", "router", "packet",
        "connectivity", "firewall", "internet",
        "bandwidth", "vpn", "latency", "tcp"
    },

    "Database": {
        "database", "sql", "mysql", "postgresql",
        "query", "connection pool", "deadlock",
        "migration", "schema", "transaction"
    },

    "Authentication": {
        "authentication", "login", "jwt",
        "oauth", "token", "certificate",
        "session", "password", "sso"
    },

    "Security": {
        "security", "attack", "malware",
        "unauthorized", "vulnerability",
        "breach", "suspicious", "intrusion"
    },

    "Performance": {
        "performance", "slow", "latency",
        "response time", "bottleneck",
        "throughput", "cpu", "load"
    },

    "Deployment": {
        "deployment", "rollback", "release",
        "pipeline", "migration", "ci/cd",
        "build", "version", "update"
    },

    "Infrastructure": {
        "infrastructure", "server", "kubernetes",
        "docker", "container", "pod",
        "cluster", "node", "cloud"
    },

    "Storage": {
        "storage", "disk", "upload",
        "backup", "filesystem", "volume",
        "capacity", "bucket"
    },

    "Application": {
        "application", "api", "exception",
        "http 500", "crash", "bug",
        "endpoint", "runtime"
    },

    "Memory": {
        "memory", "ram", "heap",
        "cache", "oom", "memory leak",
        "garbage collection"
    },

    "Configuration": {
        "configuration", "config",
        "environment variable", "settings",
        "smtp", "credentials", "permissions"
    },

    "Hardware": {
        "hardware", "temperature", "fan",
        "power supply", "processor",
        "motherboard", "overheating"
    }

}


# ==========================================
# COMMON WORDS TO IGNORE
# ==========================================

STOP_WORDS = {

    "the", "a", "an", "is", "are", "was",
    "were", "be", "been", "being", "and",
    "or", "of", "to", "in", "on", "for",
    "with", "from", "by", "at", "as",
    "it", "this", "that", "has", "have",
    "had", "after", "before", "during",
    "when", "while", "can", "could",
    "should", "would", "not", "but",
    "our", "their", "your", "all",
    "incident", "problem", "service",
    "issue", "solution", "status",
    "severity", "category", "resolved",
    "reported", "source", "engineer",
    "historical", "successful", "failed",
    "current", "minutes", "root", "cause"

}


# ==========================================
# NORMALIZE TEXT
# ==========================================

def normalize_text(text):

    return " ".join(
        str(text).lower().split()
    )


# ==========================================
# EXTRACT MEANINGFUL WORDS
# ==========================================

def tokenize(text):

    text = normalize_text(text)

    words = re.findall(
        r"[a-z][a-z0-9_/-]*|\d{3}",
        text
    )

    return {

        word

        for word in words

        if word not in STOP_WORDS
        and len(word) > 2
        and not re.fullmatch(r"inc-\d+", word)

    }


# ==========================================
# DETECT TECHNICAL CATEGORIES
# ==========================================

def detect_categories(text):

    text = normalize_text(text)

    detected = {}

    for category, keywords in CATEGORY_KEYWORDS.items():

        matched_keywords = []

        for keyword in keywords:

            pattern = (
                r"(?<!\w)"
                + re.escape(keyword)
                + r"(?!\w)"
            )

            if re.search(pattern, text):

                matched_keywords.append(keyword)

        if matched_keywords:

            detected[category] = {

                "score": len(matched_keywords),

                "matched_keywords": matched_keywords

            }

    return detected


# ==========================================
# CALCULATE WORD SIMILARITY
# ==========================================

def calculate_word_similarity(query, memory):

    query_words = tokenize(query)

    memory_words = tokenize(memory)

    if not query_words or not memory_words:

        return 0.0

    common_words = query_words.intersection(
        memory_words
    )

    similarity = len(common_words) / math.sqrt(

        len(query_words) * len(memory_words)

    )

    return similarity


# ==========================================
# CALCULATE CATEGORY SIMILARITY
# ==========================================

def calculate_category_similarity(query, memory):

    query_categories = detect_categories(query)

    memory_categories = detect_categories(memory)

    if not query_categories or not memory_categories:

        return 0.0

    common_categories = (

        set(query_categories)
        .intersection(memory_categories)

    )

    if not common_categories:

        return 0.0

    total_query_weight = sum(

        item["score"]
        for item in query_categories.values()

    )

    matched_weight = sum(

        query_categories[category]["score"]

        for category in common_categories

    )

    return matched_weight / total_query_weight


# ==========================================
# CALCULATE FINAL RELEVANCE SCORE
# ==========================================

def calculate_relevance(query, memory):

    word_score = calculate_word_similarity(
        query,
        memory
    )

    category_score = calculate_category_similarity(
        query,
        memory
    )

    common_words = tokenize(query).intersection(
        tokenize(memory)
    )

    # Category alone is insufficient evidence.

    if len(common_words) < 2:

        return 0.0

    final_score = (

        (word_score * 0.70)

        +

        (category_score * 0.30)

    )

    return round(final_score, 4)


# ==========================================
# FILTER AND RANK MEMORIES
# ==========================================

def filter_relevant_memories(

    query,
    memories,
    min_score=MIN_RELEVANCE_SCORE,
    max_results=MAX_RELEVANT_MEMORIES

):

    if not isinstance(query, str) or not query.strip():

        raise ValueError("Query cannot be empty.")

    if not memories:

        return []

    relevant_memories = []

    for memory in memories:

        memory_text = memory.get("text", "")

        if not isinstance(memory_text, str):
            continue

        if not memory_text.strip():
            continue

        score = calculate_relevance(

            query,

            memory_text

        )

        if score >= min_score:

            updated_memory = memory.copy()

            updated_memory["relevance_score"] = score

            updated_memory["matched_keywords"] = sorted(

                tokenize(query).intersection(
                    tokenize(memory_text)
                )

            )

            relevant_memories.append(updated_memory)

    # Highest relevance first

    relevant_memories.sort(

        key=lambda item: item["relevance_score"],

        reverse=True

    )

    return relevant_memories[:max_results]


# ==========================================
# GENERATE FILTERING SUMMARY
# ==========================================

def get_filtering_summary(

    original_memories,
    relevant_memories

):

    total = len(original_memories)

    accepted = len(relevant_memories)

    rejected = total - accepted

    return {

        "total_retrieved": total,

        "relevant_memories": accepted,

        "filtered_out": rejected,

        "retention_percentage": round(

            (accepted / total) * 100, 2

        ) if total else 0

    }