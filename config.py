"""
项目配置文件
"""
import os
import sys


def get_resource_path(relative_path):
    """
    获取资源文件的路径（支持打包后的exe）
    
    Args:
        relative_path: 相对路径
        
    Returns:
        绝对路径
    """
    if getattr(sys, 'frozen', False):
        # 如果是打包后的exe，使用_MEIPASS
        base_path = sys._MEIPASS
    else:
        # 如果是开发环境，使用当前目录
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    return os.path.join(base_path, relative_path)


# PubMed API配置
PUBMED_BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
PUBMED_SEARCH_URL = f"{PUBMED_BASE_URL}/esearch.fcgi"
PUBMED_SUMMARY_URL = f"{PUBMED_BASE_URL}/esummary.fcgi"
PUBMED_FETCH_URL = f"{PUBMED_BASE_URL}/efetch.fcgi"
PUBMED_EFETCH_URL = PUBMED_FETCH_URL  # E-fetch API URL

# API限制配置
PUBMED_MAX_RESULTS_PER_REQUEST = 100  # PubMed单次请求最大返回数
PUBMED_RATE_LIMIT = 3  # 每秒请求数限制（避免被封）
ABSTRACT_BATCH_SIZE = 10  # Abstract批量获取大小

# 文件配置
if getattr(sys, 'frozen', False):
    # 打包后的exe：数据目录在用户Downloads目录下
    USER_DOWNLOADS = os.path.expanduser("~\\Downloads\\LiteratureTool")
    DATA_DIR = os.path.join(USER_DOWNLOADS, "data")
    OUTPUT_DIR = os.path.join(USER_DOWNLOADS, "output")
    LOG_DIR = os.path.join(USER_DOWNLOADS, "logs")
else:
    # 开发环境：使用项目目录
    DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")

# 期刊IF文件路径（使用get_resource_path支持打包）
JOURNAL_IF_FULLNAME_FILE = get_resource_path("Journal IF_Rank_Fixed.xlsx")

# NLM Catalog API (用于查询期刊全称)
NLM_CATALOG_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"

# 确保目录存在
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# Excel列名配置
SEARCH_RESULT_COLUMNS = [
    '序号', '标题', '发表年份', '发表月份', 'Journal', 'DOI', 'PubMed链接'
]

ENHANCED_RESULT_COLUMNS = SEARCH_RESULT_COLUMNS + ['IF', 'Rank']

FINAL_RESULT_COLUMNS = ENHANCED_RESULT_COLUMNS + ['Abstract']

# 文章类型映射
ARTICLE_TYPES = {
    '1': 'Research Article',
    '2': 'Review',
}
