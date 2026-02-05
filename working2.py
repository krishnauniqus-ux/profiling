import streamlit as st
import pandas as pd
import numpy as np
import json
import re
import unicodedata
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, asdict, field
from io import BytesIO, StringIO
import base64
from collections import defaultdict
import difflib
from rapidfuzz import fuzz, process, utils
from metaphone import doublemetaphone
import jellyfish

# Must be first Streamlit command
st.set_page_config(
    page_title="Advanced Data Profiler Pro",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== COMPREHENSIVE CSS ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300 ;400;500;600;700&display=swap');
    
    * { font-family: 'Inter', sans-serif; }
    
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .sub-header {
        text-align: center;
        color: #64748b;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: white;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        border: 1px solid #e2e8f0;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .metric-label {
        font-size: 0.875rem;
        color: #64748b;
        font-weight: 500;
        margin-top: 8px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .score-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 24px;
        padding: 20px;
        text-align: center;
        color: white;
        margin: 20px 0;
        box-shadow: 0 20px 40px -10px rgba(102, 126, 234, 0.4);
    }
    
    .score-value {
        font-size: 2.5rem;
        font-weight: 200;
        line-height: 1;
    }
    
    .score-label {
        font-size: 1.2rem;
        opacity: 0.9;
        # margin-top: 10px;
    }
    
    .status-excellent { background: #dcfce7; color: #166534; padding: 6px 16px; border-radius: 20px; font-weight: 600; }
    .status-good { background: #dbeafe; color: #1e40af; padding: 6px 16px; border-radius: 20px; font-weight: 600; }
    .status-warning { background: #fef3c7; color: #92400e; padding: 6px 16px; border-radius: 20px; font-weight: 600; }
    .status-critical { background: #fee2e2; color: #991b1b; padding: 6px 16px; border-radius: 20px; font-weight: 600; }
    
    .card {
        background: white;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        border: 1px solid #e2e8f0;
        margin-bottom: 20px;
    }
    
    .card-header {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1e293b;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 10px;
        padding-bottom: 15px;
        border-bottom: 2px solid #f1f5f9;
    }
    
    .duplicate-group {
        background: #f8fafc;
        border: 2px solid #e2e8f0;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
        transition: all 0.3s ease;
    }
    
    .duplicate-group:hover {
        border-color: #667eea;
        box-shadow: 0 10px 20px -5px rgba(102, 126, 234, 0.1);
    }
    
    .similarity-bar {
        height: 8px;
        background: #e2e8f0;
        border-radius: 4px;
        overflow: hidden;
        margin: 10px 0;
    }
    
    .similarity-fill {
        height: 100%;
        border-radius: 4px;
        transition: width 0.5s ease;
    }
    
    .btn-primary {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 12px 24px;
        border-radius: 8px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s;
        width: 100%;
    }
    
    .btn-primary:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 20px -5px rgba(102, 126, 234, 0.4);
    }
    
    .btn-danger {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        color: white;
        border: none;
        padding: 8px 16px;
        border-radius: 6px;
        font-weight: 500;
        cursor: pointer;
    }
    
    .btn-success {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        border: none;
        padding: 8px 16px;
        border-radius: 6px;
        font-weight: 500;
        cursor: pointer;
    }
    
    .insight-card {
        background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
        border-left: 4px solid #3b82f6;
        padding: 16px;
        border-radius: 8px;
        margin: 10px 0;
    }
    
    .warning-card {
        background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
        border-left: 4px solid #f59e0b;
        padding: 16px;
        border-radius: 8px;
        margin: 10px 0;
    }
    
    .success-card {
        background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
        border-left: 4px solid #10b981;
        padding: 16px;
        border-radius: 8px;
        margin: 10px 0;
    }
    
    .data-preview-container {
        background: #f8fafc;
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
        border: 2px solid #e2e8f0;
    }
    
    .preview-header {
        font-weight: 600;
        color: #475569;
        margin-bottom: 10px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    
    .column-toggle {
        background: white;
        padding: 4px 12px;
        border-radius: 20px;
        border: 1px solid #cbd5e1;
        font-size: 0.875rem;
        margin: 4px;
        cursor: pointer;
        transition: all 0.2s;
    }
    
    .column-toggle:hover {
        background: #eff6ff;
        border-color: #3b82f6;
    }
    
    .column-toggle.active {
        background: #3b82f6;
        color: white;
        border-color: #3b82f6;
    }
    
    .tab-content {
        animation: fadeIn 0.5s ease;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #f8fafc;
        padding: 8px;
        border-radius: 12px;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 12px 24px;
        border-radius: 8px;
        font-weight: 500;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
    }
    
    .operation-log {
        background: #1e293b;
        color: #e2e8f0;
        padding: 16px;
        border-radius: 12px;
        font-family: 'Monaco', monospace;
        font-size: 0.875rem;
        max-height: 300px;
        overflow-y: auto;
    }
    
    .operation-item {
        padding: 4px 0;
        border-bottom: 1px solid #334155;
    }
    
    .operation-item:last-child {
        border-bottom: none;
    }
    
    .timestamp {
        color: #64748b;
        font-size: 0.75rem;
    }
    
    .loading-spinner {
        text-align: center;
        padding: 40px;
    }
    
    .error-box {
        background: #fee2e2;
        border: 1px solid #ef4444;
        color: #991b1b;
        padding: 16px;
        border-radius: 8px;
        margin: 10px 0;
    }
    
    .info-box {
        background: #dbeafe;
        border: 1px solid #3b82f6;
        color: #1e40af;
        padding: 16px;
        border-radius: 8px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# ==================== DATA CLASSES ====================

@dataclass
class ColumnProfile:
    column_name: str
    dtype: str
    total_rows: int
    null_count: int
    null_percentage: float
    unique_count: int
    unique_percentage: float
    duplicate_count: int
    memory_usage: str
    special_chars: List[str]
    outliers: Dict
    suggestions: List[str]
    sample_values: List[Any]
    fuzzy_keys: List[str] = field(default_factory=list)

@dataclass
class DuplicateGroup:
    group_id: int
    indices: List[int]
    values: List[Dict]
    match_type: str
    similarity_score: Optional[float] = None
    key_columns: List[str] = field(default_factory=list)
    representative_value: Optional[str] = None

@dataclass
class DataQualityReport:
    total_rows: int
    total_columns: int
    total_cells: int
    missing_cells: int
    missing_percentage: float
    exact_duplicate_rows: int
    exact_duplicate_percentage: float
    fuzzy_duplicate_groups: int
    fuzzy_duplicate_rows: int
    columns_with_issues: List[str]
    overall_score: float
    fuzzy_match_summary: Dict = field(default_factory=dict)

# ==================== CORE CLASSES ====================

class FuzzyMatcher:
    def __init__(self, algorithm: str = 'rapidfuzz', threshold: float = 85.0):
        self.algorithm = algorithm
        self.threshold = threshold
        self.supported_algorithms = {
            'rapidfuzz': self._rapidfuzz_match,
            'difflib': self._difflib_match,
            'jaro_winkler': self._jaro_winkler_match,
            'metaphone': self._metaphone_match,
            'combined': self._combined_match
        }
    
    def _normalize_text(self, text: str) -> str:
        if pd.isna(text):
            return ""
        text = str(text).lower().strip()
        text = re.sub(r'[^\w\s]', '', text)
        text = ' '.join(text.split())
        text = ''.join(c for c in unicodedata.normalize('NFD', text)
                      if unicodedata.category(c) != 'Mn')
        return text
    
    def _rapidfuzz_match(self, str1: str, str2: str) -> float:
        return fuzz.ratio(str1, str2)
    
    def _difflib_match(self, str1: str, str2: str) -> float:
        return difflib.SequenceMatcher(None, str1, str2).ratio() * 100
    
    def _jaro_winkler_match(self, str1: str, str2: str) -> float:
        return jellyfish.jaro_winkler_similarity(str1, str2) * 100
    
    def _metaphone_match(self, str1: str, str2: str) -> float:
        meta1 = doublemetaphone(str1)
        meta2 = doublemetaphone(str2)
        if meta1[0] == meta2[0]:
            return 100.0
        elif meta1[0] == meta2[1] or meta1[1] == meta2[0]:
            return 85.0
        elif meta1[1] == meta2[1] and meta1[1]:
            return 70.0
        return 0.0
    
    def _combined_match(self, str1: str, str2: str) -> float:
        scores = [
            self._rapidfuzz_match(str1, str2) * 0.4,
            self._jaro_winkler_match(str1, str2) * 0.4,
            self._metaphone_match(str1, str2) * 0.2
        ]
        return sum(scores)
    
    def find_duplicate_groups(self, series: pd.Series) -> List[DuplicateGroup]:
        values = series.dropna().astype(str).tolist()
        indices = series.dropna().index.tolist()
        
        if len(values) < 2:
            return []
        
        normalized_map = {i: self._normalize_text(v) for i, v in zip(indices, values)}
        processed = set()
        groups = []
        group_id = 0
        
        for i, (idx1, val1) in enumerate(zip(indices, values)):
            if idx1 in processed:
                continue
            
            group_indices = [idx1]
            group_values = [val1]
            normalized1 = normalized_map[idx1]
            
            for idx2, val2 in zip(indices[i+1:], values[i+1:]):
                if idx2 in processed:
                    continue
                
                normalized2 = normalized_map[idx2]
                score = self.supported_algorithms[self.algorithm](normalized1, normalized2)
                
                if score >= self.threshold:
                    group_indices.append(idx2)
                    group_values.append(val2)
                    processed.add(idx2)
            
            if len(group_indices) > 1:
                processed.add(idx1)
                group_id += 1
                groups.append(DuplicateGroup(
                    group_id=group_id,
                    indices=group_indices,
                    values=[{series.name: v} for v in group_values],
                    match_type='fuzzy',
                    similarity_score=self.supported_algorithms[self.algorithm](
                        self._normalize_text(group_values[0]),
                        self._normalize_text(group_values[1])
                    ) if len(group_values) > 1 else 100.0,
                    key_columns=[series.name],
                    representative_value=group_values[0]
                ))
        
        return groups

class AdvancedTitleCase:
    SMALL_WORDS = {'a', 'an', 'and', 'as', 'at', 'but', 'by', 'en', 'for', 'from', 
                   'how', 'if', 'in', 'neither', 'nor', 'of', 'on', 'onto', 'or', 
                   'per', 'so', 'than', 'that', 'the', 'to', 'until', 'up', 'upon', 
                   'v', 'v.', 'via', 'vs', 'vs.', 'when', 'with', 'without', 'yet'}
    
    ALWAYS_CAP = {'II', 'III', 'IV', 'VI', 'VII', 'VIII', 'IX', 'XI', 'XII',
                  'ID', 'TV', 'OK', 'AI', 'ML', 'API', 'URL', 'HTTP', 'HTTPS',
                  'SQL', 'NoSQL', 'JSON', 'XML', 'HTML', 'CSS', 'UI', 'UX',
                  'CEO', 'CTO', 'CFO', 'COO', 'CMO', 'VP', 'SVP', 'EVP',
                  'PhD', 'MD', 'JD', 'MBA', 'BA', 'BS', 'MA', 'MS', 'RN', 'CPA',
                  'IBM', 'AWS', 'GCP', 'Azure', 'SaaS', 'PaaS', 'IaaS'}
    
    @classmethod
    def convert(cls, text: str, style: str = 'apa') -> str:
        if not text or pd.isna(text):
            return text
        
        words = str(text).split()
        if not words:
            return text
        
        result = []
        
        for i, word in enumerate(words):
            if '-' in word:
                parts = word.split('-')
                processed_parts = [cls._process_word(p, i, len(words), style) for p in parts]
                result.append('-'.join(processed_parts))
            else:
                result.append(cls._process_word(word, i, len(words), style))
        
        return ' '.join(result)
    
    @classmethod
    def _process_word(cls, word: str, index: int, total: int, style: str) -> str:
        word_upper = word.upper()
        word_lower = word.lower()
        
        if word_upper in cls.ALWAYS_CAP or (word.isupper() and 2 <= len(word) <= 5):
            return word_upper
        
        if index == 0 or index == total - 1:
            return word.capitalize()
        
        if style == 'apa':
            if word_lower in cls.SMALL_WORDS:
                return word_lower
            return word.capitalize()
        elif style == 'chicago':
            if word_lower in cls.SMALL_WORDS and len(word) < 4:
                return word_lower
            return word.capitalize()
        elif style == 'sentence':
            if index == 0:
                return word.capitalize()
            return word_lower
        
        return word.capitalize()

# ==================== SESSION STATE MANAGEMENT ====================

def init_session_state():
    """Initialize all session state variables"""
    defaults = {
        'df': None,
        'original_df': None,
        'filename': "dataset",
        'column_profiles': {},
        'quality_report': None,
        'fixes_applied': [],
        'exact_duplicates': [],
        'fuzzy_duplicates': [],
        'fuzzy_matcher': FuzzyMatcher(),
        'selected_original_cols': [],
        'selected_transformed_cols': [],
        'current_tab': "📊 Dashboard",
        'last_operation': None,
        'operation_count': 0,
        'data_loaded': False
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def update_dataframe(new_df: pd.DataFrame, operation: str):
    """Update dataframe and log operation immediately"""
    st.session_state.df = new_df.copy()
    st.session_state.fixes_applied.append({
        'timestamp': datetime.now().strftime("%H:%M:%S"),
        'operation': operation,
        'rows': len(new_df),
        'columns': len(new_df.columns)
    })
    st.session_state.last_operation = operation
    st.session_state.operation_count += 1
    # Recalculate profiles
    recalculate_profiles()

def recalculate_profiles():
    """Recalculate all profiles and quality metrics"""
    if st.session_state.df is None:
        return
    
    try:
        profiler = DataProfilerEngine(st.session_state.df, st.session_state.filename)
        profiler.profile()
        
        st.session_state.column_profiles = profiler.column_profiles
        st.session_state.quality_report = profiler.quality_report
        st.session_state.exact_duplicates = profiler.exact_duplicates
        st.session_state.fuzzy_duplicates = profiler.fuzzy_duplicates
    except Exception as e:
        st.error(f"Error recalculating profiles: {str(e)}")

# ==================== PROFILER ENGINE ====================

class DataProfilerEngine:
    def __init__(self, df: pd.DataFrame, filename: str = "data"):
        self.df = df.copy()
        self.original_df = df.copy()
        self.filename = filename
        self.column_profiles: Dict[str, ColumnProfile] = {}
        self.quality_report: Optional[DataQualityReport] = None
        self.exact_duplicates: List[DuplicateGroup] = []
        self.fuzzy_duplicates: List[DuplicateGroup] = []
        
    def detect_special_characters(self, series: pd.Series) -> List[str]:
        special_chars = defaultdict(int)
        for value in series.dropna().astype(str):
            for char in value:
                if ord(char) > 127:
                    try:
                        name = unicodedata.name(char, 'UNKNOWN')
                        special_chars[f"{name}"] += 1
                    except:
                        special_chars[f"Unicode U+{ord(char):04X}"] += 1
                elif ord(char) < 32 and char not in ['\n', '\r', '\t']:
                    special_chars[f"Control Char"] += 1
                elif char in ['\xa0', '\u200b', '\ufeff']:
                    special_chars["Invisible Character"] += 1
        
        sorted_chars = sorted(special_chars.items(), key=lambda x: x[1], reverse=True)
        return [f"{char} ({count}x)" for char, count in sorted_chars[:5]]
    
    def find_exact_duplicates(self, subset: Optional[List[str]] = None) -> List[DuplicateGroup]:
        if subset is None:
            subset = self.df.columns.tolist()
        
        def row_hash(row):
            return hashlib.md5(str(row.values).encode()).hexdigest()
        
        hash_groups = defaultdict(list)
        for idx, row in self.df[subset].iterrows():
            h = row_hash(row)
            hash_groups[h].append(idx)
        
        groups = []
        for group_id, (hash_val, indices) in enumerate([item for item in hash_groups.items() if len(item[1]) > 1], 1):
            group_values = self.df.loc[indices[0], subset].to_dict()
            groups.append(DuplicateGroup(
                group_id=group_id,
                indices=indices,
                values=[self.df.loc[idx, subset].to_dict() for idx in indices],
                match_type='exact',
                similarity_score=100.0,
                key_columns=subset,
                representative_value=str(group_values)
            ))
        
        self.exact_duplicates = groups
        return groups
    
    def find_fuzzy_duplicates(self, columns: List[str], threshold: float = 85.0, algorithm: str = 'rapidfuzz') -> List[DuplicateGroup]:
        matcher = FuzzyMatcher(algorithm=algorithm, threshold=threshold)
        all_groups = []
        group_id = 0
        
        for col in columns:
            if not pd.api.types.is_string_dtype(self.df[col]):
                continue
            
            col_groups = matcher.find_duplicate_groups(self.df[col])
            for group in col_groups:
                group_id += 1
                group.group_id = group_id
                group.values = [self.df.loc[idx].to_dict() for idx in group.indices]
                all_groups.append(group)
        
        self.fuzzy_duplicates = all_groups
        return all_groups
    
    def analyze_column(self, column: str) -> ColumnProfile:
        series = self.df[column]
        total_rows = len(series)
        null_count = series.isnull().sum()
        null_percentage = (null_count / total_rows) * 100 if total_rows > 0 else 0
        unique_count = series.nunique()
        unique_percentage = (unique_count / total_rows) * 100 if total_rows > 0 else 0
        duplicate_count = total_rows - unique_count
        
        memory_bytes = series.memory_usage(deep=True)
        memory_usage = f"{memory_bytes / 1024:.2f} KB" if memory_bytes > 1024 else f"{memory_bytes} bytes"
        
        special_chars = self.detect_special_characters(series)
        
        # FIXED: Skip outlier detection for boolean columns
        outlier_info = {"count": 0, "bounds": (None, None), "samples": []}
        if pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series):
            Q1 = series.quantile(0.25)
            Q3 = series.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            outliers = series[(series < lower_bound) | (series > upper_bound)]
            outlier_info = {
                "count": len(outliers),
                "bounds": (lower_bound, upper_bound),
                "samples": outliers.head(3).tolist()
            }
        
        sample_values = series.dropna().head(3).tolist()
        
        fuzzy_keys = []
        if pd.api.types.is_string_dtype(series):
            if unique_count / total_rows < 0.9:
                fuzzy_keys.append("High similarity potential")
        
        suggestions = self._generate_suggestions(column, series, null_percentage, 
                                                unique_percentage, special_chars, 
                                                outlier_info, fuzzy_keys)
        
        return ColumnProfile(
            column_name=column,
            dtype=str(series.dtype),
            total_rows=total_rows,
            null_count=null_count,
            null_percentage=null_percentage,
            unique_count=unique_count,
            unique_percentage=unique_percentage,
            duplicate_count=duplicate_count,
            memory_usage=memory_usage,
            special_chars=special_chars,
            outliers=outlier_info,
            suggestions=suggestions,
            sample_values=sample_values,
            fuzzy_keys=fuzzy_keys
        )
    
    def _generate_suggestions(self, column, series, null_pct, unique_pct, special_chars, outlier_info, fuzzy_keys):
        suggestions = []
        if null_pct > 0:
            severity = "🔴" if null_pct > 50 else "🟡" if null_pct > 10 else "🟢"
            suggestions.append(f"{severity} {null_pct:.1f}% missing values")
        if special_chars:
            suggestions.append(f"🧹 {len(special_chars)} special character types")
        if outlier_info["count"] > 0:
            suggestions.append(f"📉 {outlier_info['count']} statistical outliers")
        if fuzzy_keys:
            suggestions.append("🔍 Candidate for fuzzy matching")
        if unique_pct == 100 and null_pct == 0:
            suggestions.append("✅ Primary key candidate")
        if unique_pct < 5:
            suggestions.append("⚠️ Low cardinality - consider categorical")
        if pd.api.types.is_string_dtype(series):
            sample = series.dropna().astype(str)
            if any(s != s.strip() for s in sample):
                suggestions.append("✂️ Leading/trailing whitespace")
            if any(s != s.lower() and s != s.upper() and s != s.title() for s in sample):
                suggestions.append("📝 Inconsistent text casing")
        return suggestions
    
    def profile(self):
        for column in self.df.columns:
            self.column_profiles[column] = self.analyze_column(column)
        self.quality_report = self.generate_quality_report()
    
    def generate_quality_report(self):
        total_rows = len(self.df)
        total_columns = len(self.df.columns)
        total_cells = total_rows * total_columns
        missing_cells = self.df.isnull().sum().sum()
        missing_percentage = (missing_cells / total_cells) * 100 if total_cells > 0 else 0
        
        exact_dups = self.find_exact_duplicates()
        exact_duplicate_rows = sum(len(g.indices) - 1 for g in exact_dups)
        
        # FIXED: Handle case where there are no string columns
        string_cols = self.df.select_dtypes(include=['object']).columns[:3].tolist()
        if not string_cols:
            string_cols = []
        
        fuzzy_dups = self.find_fuzzy_duplicates(string_cols, threshold=90) if string_cols else []
        fuzzy_duplicate_rows = sum(len(g.indices) for g in fuzzy_dups)
        
        columns_with_issues = [
            col for col, profile in self.column_profiles.items()
            if profile.null_count > 0 or profile.special_chars or profile.outliers["count"] > 0
        ]
        
        score = 100
        score -= min(missing_percentage * 1.5, 25)
        score -= min((exact_duplicate_rows / max(total_rows, 1)) * 100 * 0.5, 20)
        score -= min((fuzzy_duplicate_rows / max(total_rows, 1)) * 100 * 0.3, 15)
        score -= min(len(columns_with_issues) / max(total_columns, 1) * 20, 20)
        
        return DataQualityReport(
            total_rows=total_rows,
            total_columns=total_columns,
            total_cells=total_cells,
            missing_cells=missing_cells,
            missing_percentage=missing_percentage,
            exact_duplicate_rows=exact_duplicate_rows,
            exact_duplicate_percentage=(exact_duplicate_rows / max(total_rows, 1)) * 100,
            fuzzy_duplicate_groups=len(fuzzy_dups),
            fuzzy_duplicate_rows=fuzzy_duplicate_rows,
            columns_with_issues=columns_with_issues,
            overall_score=max(0, min(100, score)),
            fuzzy_match_summary={
                'groups_found': len(fuzzy_dups),
                'rows_affected': fuzzy_duplicate_rows,
                'scan_columns': string_cols
            }
        )

# ==================== TRANSFORMATION FUNCTIONS ====================

def transform_standardize_columns(case: str):
    """Standardize column names"""
    df = st.session_state.df
    original_cols = list(df.columns)
    
    if case == 'snake_case':
        new_cols = [re.sub(r'(?<!^)(?=[A-Z])', '_', str(col)).lower()
                   .replace(' ', '_').replace('-', '_').replace('.', '_').replace('__', '_')
                   for col in df.columns]
    elif case == 'camelCase':
        new_cols = [str(col)[0].lower() + re.sub(r'[_\s](\w)', 
                   lambda m: m.group(1).upper(), str(col)[1:])
                   for col in df.columns]
    elif case == 'PascalCase':
        new_cols = [str(col).replace('_', ' ').replace('-', ' ').title().replace(' ', '')
                   for col in df.columns]
    elif case == 'Title Case':
        new_cols = [str(col).title() for col in df.columns]  
    elif case == 'lower':
        new_cols = [str(col).lower() for col in df.columns]
    elif case == 'upper':
        new_cols = [str(col).upper() for col in df.columns]
    elif case == 'kebab-case':
        new_cols = [str(col).lower().replace(' ', '-').replace('_', '-')
                   for col in df.columns]
    else:
        return
    
    df.columns = new_cols
    update_dataframe(df, f"Standardized columns to {case}")

def transform_remove_exact_duplicates(subset=None, keep='first'):
    """Remove exact duplicates"""
    df = st.session_state.df
    before = len(df)
    df = df.drop_duplicates(subset=subset, keep=keep)
    removed = before - len(df)
    update_dataframe(df, f"Removed {removed} exact duplicates")
    return removed

def transform_remove_fuzzy_group(group_indices, strategy='keep_first'):
    """Remove fuzzy duplicate group"""
    df = st.session_state.df
    
    if strategy == 'keep_first':
        keep_idx = group_indices[0]
        drop_indices = group_indices[1:]
    elif strategy == 'keep_last':
        keep_idx = group_indices[-1]
        drop_indices = group_indices[:-1]
    elif strategy == 'merge':
        keep_idx = group_indices[0]
        for idx in group_indices[1:]:
            for col in df.columns:
                if pd.isna(df.loc[keep_idx, col]) and not pd.isna(df.loc[idx, col]):
                    df.loc[keep_idx, col] = df.loc[idx, col]
        drop_indices = group_indices[1:]
    
    df = df.drop(drop_indices)
    update_dataframe(df, f"Merged fuzzy duplicate group ({len(group_indices)} rows)")

def transform_handle_missing(strategy='auto', columns=None):
    """Handle missing values"""
    df = st.session_state.df.copy()
    if columns is None:
        columns = df.columns.tolist()
    
    for col in columns:
        if df[col].isnull().sum() == 0:
            continue
        
        if strategy == 'auto':
            if pd.api.types.is_numeric_dtype(df[col]):
                skew = df[col].skew()
                fill_value = df[col].median() if abs(skew) > 2 else df[col].mean()
                method = 'median' if abs(skew) > 2 else 'mean'
            else:
                mode_val = df[col].mode()
                fill_value = mode_val[0] if not mode_val.empty else "UNKNOWN"
                method = 'mode'
        elif strategy == 'drop':
            df = df.dropna(subset=[col])
            continue
        elif strategy == 'mean':
            fill_value = df[col].mean()
            method = 'mean'
        elif strategy == 'median':
            fill_value = df[col].median()
            method = 'median'
        elif strategy == 'mode':
            mode_val = df[col].mode()
            fill_value = mode_val[0] if not mode_val.empty else None
            method = 'mode'
        elif strategy == 'constant':
            fill_value = 0 if pd.api.types.is_numeric_dtype(df[col]) else "MISSING"
            method = 'constant'
        else:
            continue
        
        df[col] = df[col].fillna(fill_value)
    
    update_dataframe(df, f"Handled missing values using {strategy}")

def transform_clean_special_chars(columns=None):
    """Clean special characters"""
    df = st.session_state.df.copy()
    if columns is None:
        columns = df.select_dtypes(include=['object']).columns.tolist()
    
    for col in columns:
        if not pd.api.types.is_string_dtype(df[col]):
            continue
        
        df[col] = df[col].astype(str).replace('nan', np.nan).replace('None', np.nan)
        df[col] = df[col].apply(lambda x: ''.join(c for c in unicodedata.normalize('NFD', str(x))
                                if unicodedata.category(c) != 'Mn') if pd.notna(x) else x)
        df[col] = df[col].apply(lambda x: ' '.join(str(x).split()) if pd.notna(x) else x)
        df[col] = df[col].apply(lambda x: re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', str(x))
                                if pd.notna(x) else x)
        
        replacements = {'\xa0': ' ', '\u200b': '', '\ufeff': '', '"': '"', '"': '"', ''': "'", ''': "'"}
        for old, new in replacements.items():
            df[col] = df[col].str.replace(old, new, regex=False)
    
    update_dataframe(df, f"Cleaned special characters in {len(columns)} columns")

def transform_standardize_text(columns, case='lower', title_style='apa'):
    """Standardize text case"""
    df = st.session_state.df.copy()
    
    for col in columns:
        if case == 'lower':
            df[col] = df[col].str.lower()
        elif case == 'upper':
            df[col] = df[col].str.upper()
        elif case == 'title':
            df[col] = df[col].apply(lambda x: AdvancedTitleCase.convert(x, style=title_style) if pd.notna(x) else x)
        elif case == 'sentence':
            df[col] = df[col].apply(lambda x: AdvancedTitleCase.convert(x, style='sentence') if pd.notna(x) else x)
        elif case == 'capitalize':
            df[col] = df[col].str.capitalize()
    
    update_dataframe(df, f"Standardized text case to {case}")

def transform_trim_whitespace(columns=None):
    """Trim whitespace"""
    df = st.session_state.df.copy()
    if columns is None:
        columns = df.columns.tolist()
    
    for col in columns:
        if pd.api.types.is_string_dtype(df[col]):
            df[col] = df[col].str.strip()
    
    update_dataframe(df, "Trimmed whitespace")

def transform_convert_types(conversions):
    """Convert data types"""
    df = st.session_state.df.copy()
    
    for col, dtype in conversions.items():
        if col not in df.columns:
            continue
        
        try:
            if dtype == 'datetime':
                df[col] = pd.to_datetime(df[col], errors='coerce')
            elif dtype == 'category':
                df[col] = df[col].astype('category')
            elif dtype == 'int':
                df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int64')
            elif dtype == 'float':
                df[col] = pd.to_numeric(df[col], errors='coerce')
            elif dtype == 'str':
                df[col] = df[col].astype(str).replace('nan', np.nan)
            elif dtype == 'bool':
                df[col] = df[col].astype(bool)
        except Exception as e:
            st.error(f"Error converting {col}: {e}")
    
    update_dataframe(df, f"Converted types for {len(conversions)} columns")

def transform_remove_outliers(columns=None, method='iqr'):
    """Remove outliers"""
    df = st.session_state.df.copy()
    if columns is None:
        columns = df.select_dtypes(include=[np.number]).columns.tolist()
        # FIXED: Remove boolean columns - they can't have outliers
        columns = [c for c in columns if not pd.api.types.is_bool_dtype(df[c])]
    
    before = len(df)
    for col in columns:
        if method == 'iqr':
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower = Q1 - 1.5 * IQR
            upper = Q3 + 1.5 * IQR
            # FIXED: Added proper parentheses around the AND condition
            df = df[((df[col] >= lower) & (df[col] <= upper)) | df[col].isnull()]
        elif method == 'zscore':
            z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
            df = df[z_scores < 3]
    
    removed = before - len(df)
    update_dataframe(df, f"Removed {removed} outliers using {method}")

def transform_auto_fix():
    """Apply all automatic fixes"""
    df = st.session_state.df.copy()
    
    # Remove exact duplicates
    before = len(df)
    df = df.drop_duplicates(keep='first')
    dup_removed = before - len(df)
    
    # Handle missing values
    for col in df.columns:
        if df[col].isnull().sum() == 0:
            continue
        if pd.api.types.is_numeric_dtype(df[col]) and not pd.api.types.is_bool_dtype(df[col]):
            fill_value = df[col].median() if abs(df[col].skew()) > 2 else df[col].mean()
        else:
            mode_val = df[col].mode()
            fill_value = mode_val[0] if not mode_val.empty else "UNKNOWN"
        df[col] = df[col].fillna(fill_value)
    
    # Clean special characters
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].astype(str).replace('nan', np.nan)
        df[col] = df[col].apply(lambda x: ''.join(c for c in unicodedata.normalize('NFD', str(x))
                                if unicodedata.category(c) != 'Mn') if pd.notna(x) else x)
        df[col] = df[col].str.replace('\xa0', ' ', regex=False)
    
    # Trim whitespace
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]):
            df[col] = df[col].str.strip()
    
    # Standardize column names
    df.columns = [re.sub(r'(?<!^)(?=[A-Z])', '_', str(col)).lower()
                 .replace(' ', '_').replace('-', '_').replace('.', '_')
                 for col in df.columns]
    
    update_dataframe(df, f"Auto-fix: removed {dup_removed} duplicates, cleaned text, standardized names")

# ==================== UI COMPONENTS ====================

def render_header():
    st.markdown('<h1 class="main-header">Advanced Data Profiler Pro</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Real-time Data Quality Analysis & Intelligent Standardization</p>', unsafe_allow_html=True)

def render_file_upload():
    """File upload with better error handling"""
    uploaded_file = st.file_uploader(
        "📁 Upload your data file (CSV, Excel, JSON, Parquet)",
        type=['csv', 'xlsx', 'xls', 'json', 'parquet', 'tsv'],
        key="file_uploader"
    )
    
    if uploaded_file is not None and st.session_state.df is None:
        try:
            ext = uploaded_file.name.split('.')[-1].lower()
            
            with st.spinner('🔍 Loading and analyzing...'):
                if ext == 'csv':
                    encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
                    df = None
                    for enc in encodings:
                        try:
                            uploaded_file.seek(0)
                            df = pd.read_csv(uploaded_file, encoding=enc)
                            break
                        except UnicodeDecodeError:
                            continue
                    if df is None:
                        raise ValueError("Could not decode CSV file with any encoding")
                elif ext in ['xlsx', 'xls']:
                    df = pd.read_excel(uploaded_file)
                elif ext == 'json':
                    df = pd.read_json(uploaded_file)
                elif ext == 'parquet':
                    df = pd.read_parquet(uploaded_file)
                elif ext == 'tsv':
                    df = pd.read_csv(uploaded_file, sep='\t')
                else:
                    raise ValueError(f"Unsupported file format: {ext}")
                
                if df is None or df.empty:
                    raise ValueError("Loaded dataframe is empty")
                
                st.session_state.original_df = df.copy()
                st.session_state.df = df
                st.session_state.filename = uploaded_file.name.rsplit('.', 1)[0]
                st.session_state.data_loaded = True
                
                # Initial profiling
                recalculate_profiles()
                
            st.success(f"✅ Loaded **{len(df):,} rows** × **{len(df.columns)} columns**")
            # st.balloons()
            # show notification  that click on close icon to see the dashboard in toast if toast is close show dashboard
            st.toast("🎉 File loaded successfully! Click the close icon of uploaded file to view the dashboard.", duration=5000)
            
            return True
            
        except Exception as e:
            st.markdown(f'<div class="error-box">❌ Error loading file: {str(e)}</div>', unsafe_allow_html=True)
            return False
    return False

def render_dashboard():
    """Fixed Dashboard with proper error handling"""
    try:
        # Check if data is loaded
        if st.session_state.df is None:
            st.markdown('<div class="info-box">📤 Please upload a data file to view the dashboard</div>', unsafe_allow_html=True)
            return
        
        # Check if quality report exists
        if st.session_state.quality_report is None:
            with st.spinner("🔄 Calculating metrics..."):
                recalculate_profiles()
        
        qr = st.session_state.quality_report
        
        if qr is None:
            st.markdown('<div class="error-box">⚠️ Unable to generate quality report. Please try re-uploading the file.</div>', unsafe_allow_html=True)
            return
        
        # Score Section
        score = qr.overall_score
        score_color = "#10b981" if score >= 90 else "#3b82f6" if score >= 75 else "#f59e0b" if score >= 60 else "#ef4444"
        status_text = "Excellent" if score >= 90 else "Good" if score >= 75 else "Fair" if score >= 60 else "Critical"
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown(f"""
            <div class="score-container">
                <div class="score-value" style="color: white;">{score:.0f}</div>
                <div class="score-label">Quality Score - {status_text}</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Key Metrics
        st.markdown("### 📊 Key Metrics")
        cols = st.columns(4)
        
        metrics = [
            (f"{qr.total_rows:,}", "Total Rows", "#3b82f6"),
            (f"{qr.total_columns}", "Columns", "#8b5cf6"),
            (f"{qr.missing_percentage:.1f}%", "Missing Data", "#ef4444" if qr.missing_percentage > 20 else "#10b981"),
            (f"{qr.exact_duplicate_rows:,}", "Exact Duplicates", "#f59e0b" if qr.exact_duplicate_rows > 0 else "#10b981")
        ]
        
        for col, (value, label, color) in zip(cols, metrics):
            with col:
                st.markdown(f"""
                <div class="metric-card" style="border-top: 4px solid {color};">
                    <div class="metric-value" style="color: {color};">{value}</div>
                    <div class="metric-label">{label}</div>
                </div>
                """, unsafe_allow_html=True)
        
        # Additional Metrics Row
        st.markdown("### 📈 Additional Insights")
        cols2 = st.columns(3)
        
        with cols2[0]:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value" style="color: #f59e0b;">{qr.fuzzy_duplicate_groups}</div>
                <div class="metric-label">Fuzzy Duplicate Groups</div>
            </div>
            """, unsafe_allow_html=True)
        
        with cols2[1]:
            total_cells = qr.total_cells
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value" style="color: #3b82f6;">{total_cells:,}</div>
                <div class="metric-label">Total Cells</div>
            </div>
            """, unsafe_allow_html=True)
        
        with cols2[2]:
            issues_count = len(qr.columns_with_issues)
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value" style="color: {'#ef4444' if issues_count > 0 else '#10b981'};">{issues_count}</div>
                <div class="metric-label">Columns with Issues</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Insights Section
        st.markdown("### 💡 Data Insights")
        
        insights_col1, insights_col2 = st.columns(2)
        
        with insights_col1:
            # Data Health
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">🏥 Data Health Status</div>', unsafe_allow_html=True)
            
            health_items = []
            if qr.missing_percentage < 5:
                health_items.append("✅ Low missing data (< 5%)")
            elif qr.missing_percentage < 20:
                health_items.append("⚠️ Moderate missing data (5-20%)")
            else:
                health_items.append("🔴 High missing data (> 20%)")
            
            if qr.exact_duplicate_rows == 0:
                health_items.append("✅ No exact duplicates found")
            else:
                health_items.append(f"⚠️ {qr.exact_duplicate_rows:,} duplicate rows detected")
            
            if qr.fuzzy_duplicate_groups > 0:
                health_items.append(f"🔍 {qr.fuzzy_duplicate_groups} fuzzy groups found")
            else:
                health_items.append("✅ No fuzzy duplicates detected")
            
            for item in health_items:
                st.write(item)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Column Issues
            if qr.columns_with_issues:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.markdown(f'<div class="card-header">⚠️ Columns Needing Attention ({len(qr.columns_with_issues)})</div>', unsafe_allow_html=True)
                
                for col in qr.columns_with_issues[:5]:
                    if col in st.session_state.column_profiles:
                        profile = st.session_state.column_profiles[col]
                        issues = []
                        if profile.null_count > 0:
                            issues.append(f"{profile.null_percentage:.1f}% null")
                        if profile.special_chars:
                            issues.append("special chars")
                        if profile.outliers["count"] > 0:
                            issues.append("outliers")
                        if issues:
                            st.markdown(f'<div class="warning-card"><b>{col}</b>: {", ".join(issues)}</div>', unsafe_allow_html=True)
                
                if len(qr.columns_with_issues) > 5:
                    st.caption(f"... and {len(qr.columns_with_issues) - 5} more")
                st.markdown('</div>', unsafe_allow_html=True)
        
        with insights_col2:
            # Data Distribution
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">📈 Column Distribution</div>', unsafe_allow_html=True)
            
            numeric_cols = [c for c, p in st.session_state.column_profiles.items() 
                           if 'int' in p.dtype or 'float' in p.dtype]
            
            if numeric_cols:
                selected = st.selectbox("Select numeric column:", numeric_cols, key="dist_select")
                if selected in st.session_state.df.columns:
                    data = st.session_state.df[selected].dropna()
                    if len(data) > 0:
                        st.bar_chart(data.value_counts().head(10))
                    else:
                        st.info("No data available for this column")
            else:
                st.info("No numeric columns available for visualization")
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Recent Operations
            if st.session_state.fixes_applied:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.markdown('<div class="card-header">📝 Recent Operations</div>', unsafe_allow_html=True)
                st.markdown('<div class="operation-log">', unsafe_allow_html=True)
                
                for fix in reversed(st.session_state.fixes_applied[-5:]):
                    st.markdown(f"""
                    <div class="operation-item">
                        <span class="timestamp">{fix.get('timestamp', 'N/A')}</span> - {fix.get('operation', 'Unknown')}
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown('</div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
    
    except Exception as e:
        st.markdown(f'<div class="error-box">❌ Error rendering dashboard: {str(e)}</div>', unsafe_allow_html=True)
        st.error("Please try refreshing the page or re-uploading your data file.")

def render_duplicates():
    """Comprehensive Duplicate Management"""
    if st.session_state.df is None:
        st.info("Please upload data to use duplicate detection")
        return
    
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-header">🔍 Duplicate Detection Center</div>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["📋 Exact Duplicates", "🔎 Fuzzy Duplicates"])
    
    # EXACT DUPLICATES TAB
    with tab1:
        # Refresh exact duplicates if needed
        if not st.session_state.exact_duplicates and st.session_state.quality_report:
            with st.spinner("Scanning for exact duplicates..."):
                engine = DataProfilerEngine(st.session_state.df, st.session_state.filename)
                st.session_state.exact_duplicates = engine.find_exact_duplicates()
        
        if not st.session_state.exact_duplicates:
            st.success("✅ No exact duplicates found in your dataset!")
        else:
            st.write(f"Found **{len(st.session_state.exact_duplicates)}** exact duplicate groups")
            
            # Bulk actions
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("🗑️ Remove All Exact Duplicates", type="primary", use_container_width=True):
                    transform_remove_exact_duplicates(keep='first')
                    st.rerun()
            
            with col2:
                keep_strategy = st.selectbox("Keep strategy:", ["First", "Last"], key="exact_keep")
            
            with col3:
                subset_cols = st.multiselect("Check specific columns only:", 
                                            st.session_state.df.columns.tolist(),
                                            key="exact_subset")
            
            st.divider()
            
            # Individual groups
            for group in st.session_state.exact_duplicates[:10]:  # Limit to 10 for performance
                with st.expander(f"Group #{group.group_id} - {len(group.indices)} identical rows"):
                    st.write(f"**Row Indices:** {group.indices}")
                    
                    # Preview data
                    try:
                        preview_df = st.session_state.df.loc[group.indices]
                        st.dataframe(preview_df, use_container_width=True)
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button(f"🗑️ Remove This Group", key=f"rem_exact_{group.group_id}"):
                                df = st.session_state.df.drop(group.indices[1:])
                                update_dataframe(df, f"Removed exact duplicate group {group.group_id}")
                                st.rerun()
                        with col2:
                            if st.button(f"📥 View Details", key=f"view_exact_{group.group_id}"):
                                st.json(group.values[0] if group.values else {})
                    except Exception as e:
                        st.error(f"Error displaying group: {e}")
    
    # FUZZY DUPLICATES TAB
    with tab2:
        st.write("### Configure Fuzzy Matching")
        
        config_col1, config_col2, config_col3 = st.columns(3)
        with config_col1:
            string_columns = st.session_state.df.select_dtypes(include=['object']).columns.tolist()
            fuzzy_cols = st.multiselect(
                "Columns to scan:",
                string_columns,
                default=string_columns[:2] if len(string_columns) >= 2 else string_columns,
                key="fuzzy_cols"
            )
        with config_col2:
            threshold = st.slider("Similarity Threshold", 50, 100, 85, key="fuzzy_threshold")
        with config_col3:
            algorithm = st.selectbox(
                "Algorithm:",
                ['rapidfuzz', 'jaro_winkler', 'metaphone', 'combined'],
                key="fuzzy_algo"
            )
        
        if st.button("🔍 Scan for Fuzzy Duplicates", type="primary", use_container_width=True):
            if not fuzzy_cols:
                st.warning("Please select at least one column to scan")
            else:
                with st.spinner("Scanning..."):
                    try:
                        engine = DataProfilerEngine(st.session_state.df, st.session_state.filename)
                        groups = engine.find_fuzzy_duplicates(fuzzy_cols, threshold, algorithm)
                        st.session_state.fuzzy_duplicates = groups
                        st.success(f"Found {len(groups)} fuzzy duplicate groups")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error during fuzzy matching: {e}")
        
        # Display results
        if st.session_state.fuzzy_duplicates:
            st.write(f"### Results: {len(st.session_state.fuzzy_duplicates)} groups found")
            
            for group in st.session_state.fuzzy_duplicates[:10]:  # Limit to 10
                similarity = group.similarity_score or 0
                color = "#10b981" if similarity > 95 else "#f59e0b" if similarity > 85 else "#ef4444"
                
                with st.expander(f"Group #{group.group_id} - {similarity:.1f}% similarity"):
                    st.markdown(f"""
                    <div class="similarity-bar">
                        <div class="similarity-fill" style="width: {similarity}%; background: {color};"></div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Show comparison table
                    try:
                        comparison_df = pd.DataFrame(group.values)
                        st.dataframe(comparison_df, use_container_width=True)
                        
                        action_col1, action_col2, action_col3 = st.columns(3)
                        with action_col1:
                            if st.button(f"Keep First", key=f"fuzzy_first_{group.group_id}", use_container_width=True):
                                transform_remove_fuzzy_group(group.indices, 'keep_first')
                                st.rerun()
                        with action_col2:
                            if st.button(f"Keep Last", key=f"fuzzy_last_{group.group_id}", use_container_width=True):
                                transform_remove_fuzzy_group(group.indices, 'keep_last')
                                st.rerun()
                        with action_col3:
                            if st.button(f"Merge Values", key=f"fuzzy_merge_{group.group_id}", use_container_width=True):
                                transform_remove_fuzzy_group(group.indices, 'merge')
                                st.rerun()
                    except Exception as e:
                        st.error(f"Error displaying group: {e}")
        else:
            st.info("No fuzzy duplicates found. Adjust threshold or scan columns to find similar records.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_columns():
    """Column Management"""
    if st.session_state.df is None:
        st.info("Please upload data to manage columns")
        return
    
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-header">📊 Column Management</div>', unsafe_allow_html=True)
    
    # Filters
    filter_col1, filter_col2, filter_col3 = st.columns(3)
    with filter_col1:
        filter_type = st.selectbox("Filter:", ["All", "With Issues", "Numeric", "Text", "High Missing %", "Low Cardinality"])
    with filter_col2:
        sort_by = st.selectbox("Sort by:", ["Name", "Missing %", "Uniqueness", "Memory"])
    with filter_col3:
        search = st.text_input("Search:", "")
    
    profiles = st.session_state.column_profiles
    
    if not profiles:
        st.warning("No column profiles available. Please refresh the data.")
        return
    
    # Apply filters
    filtered_profiles = profiles.copy()
    if filter_type == "With Issues":
        filtered_profiles = {k: v for k, v in profiles.items() if v.null_count > 0 or v.special_chars or v.outliers.get("count", 0) > 0}
    elif filter_type == "Numeric":
        filtered_profiles = {k: v for k, v in profiles.items() if 'int' in v.dtype or 'float' in v.dtype}
    elif filter_type == "Text":
        filtered_profiles = {k: v for k, v in profiles.items() if 'object' in v.dtype}
    elif filter_type == "High Missing %":
        filtered_profiles = {k: v for k, v in profiles.items() if v.null_percentage > 10}
    elif filter_type == "Low Cardinality":
        filtered_profiles = {k: v for k, v in profiles.items() if v.unique_percentage < 5}
    
    if search:
        filtered_profiles = {k: v for k, v in filtered_profiles.items() if search.lower() in k.lower()}
    
    # Sort
    if sort_by == "Missing %":
        filtered_profiles = dict(sorted(filtered_profiles.items(), key=lambda x: x[1].null_percentage, reverse=True))
    elif sort_by == "Uniqueness":
        filtered_profiles = dict(sorted(filtered_profiles.items(), key=lambda x: x[1].unique_percentage))
    elif sort_by == "Memory":
        def get_memory(profile):
            try:
                return float(profile.memory_usage.split()[0])
            except:
                return 0
        filtered_profiles = dict(sorted(filtered_profiles.items(), key=lambda x: get_memory(x[1])))
    
    # Bulk operations
    st.markdown("### Bulk Operations")
    bulk_col1, bulk_col2, bulk_col3 = st.columns(3)
    
    with bulk_col1:
        selected_cols = st.multiselect("Select columns:", list(filtered_profiles.keys()), key="bulk_cols")
    
    with bulk_col2:
        bulk_action = st.selectbox("Action:", ["Drop Selected", "Fill Missing (Mean)", "Fill Missing (Median)", 
                                               "Convert to Category", "Standardize Text"])
    
    with bulk_col3:
        if st.button("Apply to Selected", type="primary", use_container_width=True):
            if not selected_cols:
                st.warning("Please select columns first")
            elif bulk_action == "Drop Selected":
                df = st.session_state.df.drop(columns=selected_cols)
                update_dataframe(df, f"Dropped columns: {', '.join(selected_cols)}")
                st.rerun()
            elif "Fill Missing" in bulk_action:
                strategy = "mean" if "Mean" in bulk_action else "median"
                transform_handle_missing(strategy, selected_cols)
                st.rerun()
            elif bulk_action == "Convert to Category":
                conversions = {col: 'category' for col in selected_cols}
                transform_convert_types(conversions)
                st.rerun()
            elif bulk_action == "Standardize Text":
                transform_standardize_text(selected_cols, 'lower')
                st.rerun()
    
    st.divider()
    
    # Individual column details
    st.markdown(f"### Column Details ({len(filtered_profiles)} shown)")
    
    for col_name, profile in list(filtered_profiles.items())[:20]:  # Limit to 20
        with st.expander(f"{col_name} ({profile.dtype})"):
            metric_cols = st.columns(4)
            with metric_cols[0]:
                st.metric("Nulls", f"{profile.null_count} ({profile.null_percentage:.1f}%)")
            with metric_cols[1]:
                st.metric("Unique", f"{profile.unique_count} ({profile.unique_percentage:.1f}%)")
            with metric_cols[2]:
                st.metric("Memory", profile.memory_usage)
            with metric_cols[3]:
                if profile.outliers.get("count", 0) > 0:
                    st.metric("⚠️ Outliers", profile.outliers["count"])
            
            if profile.sample_values:
                st.write(f"**Sample Values:** {profile.sample_values}")
            
            if profile.special_chars:
                st.markdown("**Special Characters:** " + ", ".join([f"`{c}`" for c in profile.special_chars]))
            # print special characters
            if profile.suggestions:
                st.markdown("**💡 Suggestions:**")
                for sug in profile.suggestions:
                    st.write(f"- {sug}")
            
            # Column-specific actions
            action_cols = st.columns(4)
            with action_cols[0]:
                if st.button("Drop", key=f"drop_{col_name}"):
                    df = st.session_state.df.drop(columns=[col_name])
                    update_dataframe(df, f"Dropped column {col_name}")
                    st.rerun()
            with action_cols[1]:
                new_type = st.selectbox("Convert", ["", "int", "float", "str", "datetime", "category", "bool"], 
                                       key=f"conv_{col_name}")
                if new_type and st.button("Apply", key=f"apply_conv_{col_name}"):
                    transform_convert_types({col_name: new_type})
                    st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_tools():
    """Comprehensive Tools"""
    if st.session_state.df is None:
        st.info("Please upload data to use tools")
        return
    
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-header">🛠️ Data Standardization Tools</div>', unsafe_allow_html=True)
    
    tabs = st.tabs(["🏷️ Column Names", "🧹 Clean Data", "📝 Text Case", "🔧 Handle Values", "⚡ Auto Fix"])
    
    with tabs[0]:
        st.write("### Standardize Column Names")
        convention = st.selectbox("Naming Convention:", 
                                 ["Title Case", "snake_case", "camelCase", "PascalCase", "lowercase", "UPPERCASE", "kebab-case"])
        
        preview_cols = list(st.session_state.df.columns[:3])
        st.info(f"Preview: {preview_cols}")
        
        if st.button("Apply Naming Convention", type="primary", use_container_width=True):
            transform_standardize_columns(convention)
            st.success(f"✅ Converted to {convention}")
            st.rerun()
    
    with tabs[1]:
        st.write("### Clean Data")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🧹 Remove Special Characters", use_container_width=True):
                transform_clean_special_chars()
                st.success("✅ Special characters cleaned")
                st.rerun()
        with col2:
            if st.button("✂️ Trim Whitespace", use_container_width=True):
                transform_trim_whitespace()
                st.success("✅ Whitespace trimmed")
                st.rerun()
        
        st.divider()
        st.write("### Remove Duplicates")
        dup_type = st.radio("Type:", ["Exact", "Fuzzy"], horizontal=True)
        if dup_type == "Exact":
            if st.button("🗑️ Remove All Exact Duplicates", type="primary"):
                transform_remove_exact_duplicates()
                st.success("✅ Duplicates removed")
                st.rerun()
    
    with tabs[2]:
        st.write("### Advanced Text Case")
        text_cols = st.multiselect("Select text columns:", 
                                  st.session_state.df.select_dtypes(include=['object']).columns.tolist(),
                                  key="text_case_cols")
        case_type = st.selectbox("Case type:", 
                                ["lower", "UPPER", "Title Case (APA)", "Title Case (Chicago)", 
                                 "Title Case (NYT)", "Sentence case"])
        
        if text_cols and st.button("Apply Text Case", type="primary"):
            style = 'apa' if 'APA' in case_type else 'chicago' if 'Chicago' in case_type else 'nyt' if 'NYT' in case_type else 'sentence'
            case = 'title' if 'Title' in case_type or 'Sentence' in case_type else case_type.lower()
            transform_standardize_text(text_cols, case, style)
            st.success("✅ Text case standardized")
            st.rerun()
        
        # Preview
        st.divider()
        st.write("### Preview Title Case")
        sample = st.text_input("Enter sample text:", "the quick brown fox jumps over the lazy dog")
        preview_style = st.selectbox("Style:", ["apa", "chicago", "nyt", "sentence"])
        result = AdvancedTitleCase.convert(sample, preview_style)
        st.success(f"Result: **{result}**")
    
    with tabs[3]:
        st.write("### Handle Missing Values")
        missing_strategy = st.selectbox("Strategy:", 
                                       ["auto", "drop rows", "mean", "median", "mode", "constant (0/UNKNOWN)"])
        target_cols = st.multiselect("Apply to (empty = all):", 
                                    st.session_state.df.columns.tolist(),
                                    key="missing_cols")
        
        if st.button("Apply Missing Value Strategy", type="primary"):
            strategy = missing_strategy.split()[0]
            transform_handle_missing(strategy, target_cols or None)
            st.success("✅ Missing values handled")
            st.rerun()
        
        st.divider()
        st.write("### Remove Outliers")
        outlier_cols = st.multiselect("Numeric columns:", 
                                     st.session_state.df.select_dtypes(include=[np.number]).columns.tolist(),
                                     key="outlier_cols")
        outlier_method = st.radio("Method:", ["IQR", "Z-Score"], horizontal=True)
        
        if st.button("📉 Remove Outliers"):
            method = "iqr" if "IQR" in outlier_method else "zscore"
            removed = transform_remove_outliers(outlier_cols or None, method)
            st.success(f"✅ Removed {removed} outliers")
            st.rerun()
        
        st.divider()
        st.write("### Convert Data Types")
        conv_col = st.selectbox("Column:", st.session_state.df.columns.tolist(), key="conv_col")
        conv_type = st.selectbox("Convert to:", ["int", "float", "str", "datetime", "category", "bool"])
        
        if st.button("🔄 Convert Type"):
            transform_convert_types({conv_col: conv_type})
            st.success(f"✅ Converted {conv_col} to {conv_type}")
            st.rerun()
    
    with tabs[4]:
        st.write("### 🤖 Intelligent Auto-Fix")
        st.markdown("""
        This will execute:
        1. Remove exact duplicates
        2. Auto-fill missing values (smart detection)
        3. Clean special characters
        4. Trim whitespace
        5. Standardize column names to snake_case
        """)
        
        if st.button("⚡ RUN COMPLETE AUTO-FIX", type="primary", use_container_width=True):
            with st.spinner("Applying intelligent fixes..."):
                transform_auto_fix()
            st.success("✅ Auto-fix completed!")
            # st.balloons()
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_compare():
    """Enhanced Comparison with column selection"""
    if st.session_state.df is None or st.session_state.original_df is None:
        st.info("Please upload data to compare")
        return
    
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-header">⚖️ Before vs After Comparison</div>', unsafe_allow_html=True)
    
    # Column selection for comparison
    st.markdown("### 📊 Select Columns to Compare")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Original Data Columns**")
        all_original_cols = st.session_state.original_df.columns.tolist()
        selected_original = st.multiselect(
            "Show columns:", 
            all_original_cols,
            default=all_original_cols[:5] if len(all_original_cols) >= 5 else all_original_cols,
            key="compare_original_cols"
        )
    
    with col2:
        st.markdown("**Transformed Data Columns**")
        all_transformed_cols = st.session_state.df.columns.tolist()
        selected_transformed = st.multiselect(
            "Show columns:", 
            all_transformed_cols,
            default=all_transformed_cols[:5] if len(all_transformed_cols) >= 5 else all_transformed_cols,
            key="compare_transformed_cols"
        )
    
    # Comparison metrics
    try:
        comparison_data = {
            'Metric': ['Total Rows', 'Total Columns', 'Missing Values', 'Exact Duplicates', 'Memory Usage (MB)'],
            'Original': [
                len(st.session_state.original_df),
                len(st.session_state.original_df.columns),
                st.session_state.original_df.isnull().sum().sum(),
                st.session_state.original_df.duplicated().sum(),
                round(st.session_state.original_df.memory_usage(deep=True).sum() / 1024**2, 2)
            ],
            'Transformed': [
                len(st.session_state.df),
                len(st.session_state.df.columns),
                st.session_state.df.isnull().sum().sum(),
                st.session_state.df.duplicated().sum(),
                round(st.session_state.df.memory_usage(deep=True).sum() / 1024**2, 2)
            ]
        }
        
        # Calculate changes
        changes = []
        for orig, trans in zip(comparison_data['Original'], comparison_data['Transformed']):
            if isinstance(orig, (int, float)) and isinstance(trans, (int, float)):
                diff = trans - orig
                pct = (diff / orig * 100) if orig != 0 else 0
                changes.append(f"{diff:+.0f} ({pct:+.1f}%)")
            else:
                changes.append("-")
        
        comparison_data['Change'] = changes
        
        comp_df = pd.DataFrame(comparison_data)
        st.dataframe(comp_df, use_container_width=True, hide_index=True)
        
        # Visual comparison
        st.markdown("### 📈 Visual Comparison")
        
        chart_data = pd.DataFrame({
            'Metric': ['Rows', 'Missing Values', 'Duplicates'],
            'Original': [comparison_data['Original'][0], comparison_data['Original'][2], comparison_data['Original'][3]],
            'Transformed': [comparison_data['Transformed'][0], comparison_data['Transformed'][2], comparison_data['Transformed'][3]]
        })
        
        st.bar_chart(chart_data.set_index('Metric'), use_container_width=True)
        
        # Side-by-side preview
        st.markdown("### 👁️ Side-by-Side Preview")
        
        preview_col1, preview_col2 = st.columns(2)
        
        with preview_col1:
            st.markdown(f"**Original Data** ({len(st.session_state.original_df)} rows)")
            if selected_original:
                st.dataframe(st.session_state.original_df[selected_original].head(10), 
                            use_container_width=True, height=400)
            else:
                st.info("Select columns to preview")
        
        with preview_col2:
            st.markdown(f"**Transformed Data** ({len(st.session_state.df)} rows)")
            if selected_transformed:
                st.dataframe(st.session_state.df[selected_transformed].head(10), 
                            use_container_width=True, height=400)
            else:
                st.info("Select columns to preview")
    
    except Exception as e:
        st.error(f"Error in comparison: {e}")
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_preview():
    """Enhanced Preview with column toggles"""
    if st.session_state.df is None:
        st.info("Please upload data to preview")
        return
    
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-header">👁️ Data Preview</div>', unsafe_allow_html=True)
    
    # Original Data Section
    if st.session_state.original_df is not None:
        st.markdown("### 📄 Original Data")
        st.caption(f"Shape: {st.session_state.original_df.shape}")
        
        # Column toggles for original
        orig_cols = st.session_state.original_df.columns.tolist()
        selected_orig_cols = st.multiselect(
            "Select columns to display:", 
            orig_cols,
            default=orig_cols,
            key="preview_orig_cols"
        )
        
        if selected_orig_cols:
            st.dataframe(st.session_state.original_df[selected_orig_cols], 
                        use_container_width=True, height=300)
        else:
            st.info("Select at least one column to preview")
        
        st.divider()
    
    # Transformed Data Section
    st.markdown("### ✨ Transformed Data")
    st.caption(f"Shape: {st.session_state.df.shape}")
    
    # Column toggles for transformed
    trans_cols = st.session_state.df.columns.tolist()
    selected_trans_cols = st.multiselect(
        "Select columns to display:", 
        trans_cols,
        default=trans_cols,
        key="preview_trans_cols"
    )
    
    if selected_trans_cols:
        st.dataframe(st.session_state.df[selected_trans_cols], 
                    use_container_width=True, height=300)
    else:
        st.info("Select at least one column to preview")
    
    # Statistics tabs
    st.divider()
    st.markdown("### 📊 Statistics")
    
    stat_tab1, stat_tab2 = st.tabs(["Original Stats", "Transformed Stats"])
    
    with stat_tab1:
        if st.session_state.original_df is not None and selected_orig_cols:
            try:
                st.dataframe(st.session_state.original_df[selected_orig_cols].describe(include='all').T, 
                            use_container_width=True)
            except Exception as e:
                st.error(f"Error calculating statistics: {e}")
    
    with stat_tab2:
        if selected_trans_cols:
            try:
                st.dataframe(st.session_state.df[selected_trans_cols].describe(include='all').T, 
                            use_container_width=True)
            except Exception as e:
                st.error(f"Error calculating statistics: {e}")
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_export():
    """Export Data Tab"""
    if st.session_state.df is None:
        st.info("Please upload data to export")
        return
    
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-header">📥 Export Transformed Data</div>', unsafe_allow_html=True)
    
    st.markdown("### 💾 Download Options")
    
    # Format selection
    export_format = st.radio(
        "Select Format:",
        ["CSV", "Excel", "JSON", "Parquet"],
        horizontal=True
    )
    
    # Column selection for export
    st.markdown("### 📋 Select Columns to Export")
    all_cols = st.session_state.df.columns.tolist()
    export_cols = st.multiselect(
        "Columns (empty = all):",
        all_cols,
        default=all_cols,
        key="export_cols"
    )
    
    # Preview export
    if export_cols:
        preview_df = st.session_state.df[export_cols]
    else:
        preview_df = st.session_state.df
    
    st.write(f"**Export Preview:** {preview_df.shape[0]} rows × {preview_df.shape[1]} columns")
    st.dataframe(preview_df.head(5), use_container_width=True)
    
    # Export options
    st.markdown("### ⚙️ Export Options")
    
    col1, col2 = st.columns(2)
    with col1:
        include_index = st.checkbox("Include Index", value=False)
    with col2:
        if export_format == "CSV":
            encoding = st.selectbox("Encoding:", ["utf-8", "latin-1", "iso-8859-1"])
    
    # Generate download
    st.markdown("### 📥 Download File")
    
    filename = st.text_input("Filename:", st.session_state.filename + "_cleaned")
    
    if st.button("⬇️ Generate Download Link", type="primary", use_container_width=True):
        try:
            if export_format == "CSV":
                csv = preview_df.to_csv(index=include_index, encoding=encoding if 'encoding' in locals() else 'utf-8')
                st.download_button(
                    label="📄 Download CSV",
                    data=csv,
                    file_name=f"{filename}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            elif export_format == "Excel":
                buffer = BytesIO()
                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                    preview_df.to_excel(writer, index=include_index, sheet_name='Data')
                st.download_button(
                    label="📊 Download Excel",
                    data=buffer.getvalue(),
                    file_name=f"{filename}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            elif export_format == "JSON":
                json_str = preview_df.to_json(orient='records', indent=2)
                st.download_button(
                    label="📋 Download JSON",
                    data=json_str,
                    file_name=f"{filename}.json",
                    mime="application/json",
                    use_container_width=True
                )
            elif export_format == "Parquet":
                buffer = BytesIO()
                preview_df.to_parquet(buffer, index=include_index)
                st.download_button(
                    label="🗃️ Download Parquet",
                    data=buffer.getvalue(),
                    file_name=f"{filename}.parquet",
                    mime="application/octet-stream",
                    use_container_width=True
                )
        except Exception as e:
            st.error(f"Error generating file: {e}")
    
    # Export Report
    st.divider()
    st.markdown("### 📄 Export Analysis Report")
    
    if st.button("📊 Generate Full Report (JSON)", use_container_width=True):
        try:
            report_data = {
                'filename': st.session_state.filename,
                'analysis_date': datetime.now().isoformat(),
                'quality_report': asdict(st.session_state.quality_report) if st.session_state.quality_report else {},
                'operations_history': st.session_state.fixes_applied,
                'final_shape': list(st.session_state.df.shape),
                'original_shape': list(st.session_state.original_df.shape) if st.session_state.original_df is not None else []
            }
            
            report_json = json.dumps(report_data, indent=2, default=str)
            st.download_button(
                label="📥 Download Report",
                data=report_json,
                file_name=f"{st.session_state.filename}_report.json",
                mime="application/json",
                use_container_width=True
            )
        except Exception as e:
            st.error(f"Error generating report: {e}")
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_sidebar():
    """Sidebar with navigation and stats"""
    with st.sidebar:
        st.title("Krishna")
        st.image("https://images.squarespace-cdn.com/content/v1/5e80bc8633b80a08124a6245/1680002601991-S0OW4FLGZ83HKHIGF0QT/First+Picture.png ", width=1400)
        
        if st.session_state.df is not None:
            # Quick stats
            st.markdown("### 📊 Quick Stats")
            st.metric("Rows", f"{len(st.session_state.df):,}")
            st.metric("Columns", len(st.session_state.df.columns))
            
            if st.session_state.quality_report:
                st.metric("Quality Score", f"{st.session_state.quality_report.overall_score:.0f}/100")
            
            # Operations count
            if st.session_state.fixes_applied:
                st.metric("Operations", len(st.session_state.fixes_applied))
            
            st.markdown("---")
            
            # Reset button
            if st.button("🔄 Reset All Data", use_container_width=True):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()
        
        st.markdown("---")
        st.markdown("""
        **Features:**
        -  Exact & Fuzzy Duplicate Detection
        -  Advanced Title Case (APA, Chicago, NYT)
        - Smart Data Cleaning
        - Real-time Quality Dashboard
        -  Intelligent Auto-Fix
        -  Flexible Export Options
        """)

def main():
    """Main application"""
    init_session_state()
    render_header()
    render_sidebar()
    
    # File upload
    if st.session_state.df is None:
        render_file_upload()
    else:
        # Show current data info
        st.info(f"📁 Current Dataset: **{st.session_state.filename}** | **{len(st.session_state.df):,} rows** × **{len(st.session_state.df.columns)} columns** | Operations: **{st.session_state.operation_count}**")
        
        # Navigation tabs
        tabs = st.tabs(["📊 Dashboard", "🔍 Duplicates", "📋 Columns", "🛠️ Tools", "⚖️ Compare", "👁️ Preview", "📥 Export"])
        
        with tabs[0]:
            render_dashboard()
        with tabs[1]:
            render_duplicates()
        with tabs[2]:
            render_columns()
        with tabs[3]:
            render_tools()
        with tabs[4]:
            render_compare()
        with tabs[5]:
            render_preview()
        with tabs[6]:
            render_export()

if __name__ == "__main__":
    main()