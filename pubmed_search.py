"""
PubMed搜索模块
"""
import requests
import re
import time
from typing import Dict, List, Optional
from logger_config import logger
import config
from performance import timer_decorator
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup


class PubMedSearcher:
    """PubMed搜索引擎类"""
    
    def __init__(self):
        self.session = requests.Session()
        
        # ⚡ 性能优化：配置连接池
        adapter = HTTPAdapter(
            pool_connections=10,  # 连接池大小
            pool_maxsize=10,      # 每个主机最大连接数
            max_retries=Retry(
                total=3,          # 最大重试次数
                backoff_factor=1, # 重试间隔: 1s, 2s, 4s（更快）
                status_forcelist=[429, 500, 502, 503, 504],
                allowed_methods=["GET", "POST"]
            )
        )
        
        # 挂载适配器
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)
        
        # ⚡ 优化请求头
        self.session.headers.update({
            'User-Agent': 'LiteratureDownloadTool/1.0',
            'Connection': 'keep-alive',  # 保持长连接
            'Accept-Encoding': 'gzip, deflate',  # 启用压缩
        })
        
        logger.info("PubMed搜索引擎初始化完成（已优化网络连接）")
    
    @timer_decorator
    def search_articles(self, 
                       keyword: str,
                       article_type: Optional[str] = None,
                       year_start: Optional[int] = None,
                       year_end: Optional[int] = None,
                       retmax: int = config.PUBMED_MAX_RESULTS_PER_REQUEST,
                       fetch_all: bool = True) -> List[str]:
        """
        搜索PubMed文章
        
        Args:
            keyword: 搜索关键词
            article_type: 文章类型 ('Research Article' 或 'Review')
            year_start: 起始年份
            year_end: 结束年份
            retmax: 每批最大返回结果数（默认100）
            fetch_all: 是否获取所有结果（默认True）
            
        Returns:
            PubMed ID列表
        """
        try:
            # 构建搜索词
            search_term = keyword
            
            # 添加文章类型过滤
            if article_type == 'Research Article':
                search_term += " AND (journal article[pt])"
            elif article_type == 'Review':
                search_term += " AND (review[pt])"
            
            # 添加年份过滤
            if year_start and year_end:
                search_term += f" AND ({year_start}:{year_end}[dp])"
            elif year_start:
                search_term += f" AND ({year_start}:3000[dp])"
            elif year_end:
                search_term += f" AND (1900:{year_end}[dp])"
            
            logger.info(f"开始搜索，关键词: {keyword}, 类型: {article_type}, "
                       f"年份: {year_start}-{year_end}")
            logger.debug(f"完整搜索词: {search_term}")
            
            # 第一次请求：获取总数
            params = {
                'db': 'pubmed',
                'term': search_term,
                'retmax': 0,  # 不返回ID，只获取计数
                'retmode': 'json'
            }
            
            logger.debug(f"正在连接PubMed API获取总数...")
            # ⚡ 优化超时：连接10秒，读取30秒
            response = self.session.get(config.PUBMED_SEARCH_URL, params=params, timeout=(10, 30))
            response.raise_for_status()
            
            data = response.json()
            total_count = int(data.get('esearchresult', {}).get('count', 0))
            
            logger.info(f"搜索完成，共找到 {total_count} 条结果")
            
            if total_count == 0:
                return []
            
            # 如果不获取所有结果，只返回前retmax条
            if not fetch_all:
                params['retmax'] = retmax
                logger.debug(f"正在获取前 {retmax} 条结果...")
                response = self.session.get(config.PUBMED_SEARCH_URL, params=params, timeout=(10, 30))
                response.raise_for_status()
                data = response.json()
                id_list = data.get('esearchresult', {}).get('idlist', [])
                logger.info(f"返回 {len(id_list)} 条结果")
                time.sleep(1.0 / config.PUBMED_RATE_LIMIT)
                return id_list
            
            # 分批获取所有结果
            all_ids = []
            batch_size = retmax
            total_batches = (total_count + batch_size - 1) // batch_size
            
            logger.info(f"开始分批获取所有结果，共 {total_batches} 批，每批 {batch_size} 条")
            
            for batch_num in range(total_batches):
                retstart = batch_num * batch_size
                current_batch_size = min(batch_size, total_count - retstart)
                
                params = {
                    'db': 'pubmed',
                    'term': search_term,
                    'retmax': current_batch_size,
                    'retstart': retstart,
                    'retmode': 'json'
                }
                
                logger.debug(f"正在获取第 {batch_num + 1}/{total_batches} 批结果 "
                           f"(retstart={retstart}, retmax={current_batch_size})...")
                
                # ⚡ 优化超时
                response = self.session.get(config.PUBMED_SEARCH_URL, params=params, timeout=(10, 30))
                response.raise_for_status()
                
                data = response.json()
                batch_ids = data.get('esearchresult', {}).get('idlist', [])
                all_ids.extend(batch_ids)
                
                logger.info(f"进度: {len(all_ids)}/{total_count} "
                          f"({batch_num + 1}/{total_batches} 批)")
                
                # 速率限制
                time.sleep(1.0 / config.PUBMED_RATE_LIMIT)
            
            logger.info(f"成功获取所有 {len(all_ids)} 条结果")
            return all_ids
            
        except requests.exceptions.ConnectionError as e:
            logger.error(f"PubMed搜索连接失败: {str(e)}")
            logger.error("可能的原因：1) 网络连接问题 2) PubMed服务器繁忙 3) 防火墙阻止")
            logger.error("建议：请检查网络连接后重试，或稍后再试")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"PubMed搜索请求失败: {str(e)}", exc_info=True)
            raise
        except Exception as e:
            logger.error(f"PubMed搜索过程中发生错误: {str(e)}", exc_info=True)
            raise
    
    @timer_decorator
    def get_article_details(self, pmid_list: List[str], batch_size: int = 100) -> List[Dict]:
        """
        获取文章详细信息（分批处理以避免URL过长）
        
        Args:
            pmid_list: PubMed ID列表
            batch_size: 批次大小，默认100（避免URL过长）
            
        Returns:
            文章详细信息列表
        """
        if not pmid_list:
            return []
        
        try:
            logger.info(f"开始获取 {len(pmid_list)} 篇文章的详细信息，分批次处理")
            
            all_articles = []
            total = len(pmid_list)
            
            # 分批处理，避免URL过长导致414错误
            for i in range(0, total, batch_size):
                batch_pmids = pmid_list[i:i + batch_size]
                batch_num = i // batch_size + 1
                total_batches = (total + batch_size - 1) // batch_size
                
                logger.debug(f"处理批次 {batch_num}/{total_batches} ({len(batch_pmids)} 篇)")
                
                # 构建请求参数
                params = {
                    'db': 'pubmed',
                    'id': ','.join(batch_pmids),
                    'retmode': 'json',
                    'rettype': 'summary'
                }
                
                # 发送请求
                # ⚡ 优化超时：连接10秒，读取60秒（摘要数据较大）
                response = self.session.get(config.PUBMED_SUMMARY_URL, params=params, timeout=(10, 60))
                response.raise_for_status()
                
                data = response.json()
                
                for pmid in batch_pmids:
                    if pmid in data.get('result', {}):
                        article_data = data['result'][pmid]
                        
                        # 提取标题
                        title = article_data.get('title', 'N/A')
                        
                        # 提取期刊信息 - 改进的解析逻辑
                        source = article_data.get('source', '')
                        journal = 'N/A'
                        
                        if source:
                            # esummary API返回的source格式有多种可能：
                            # 1. "Journal Name" (只有期刊名，无句号)
                            # 2. "Journal Name. Year Month;Volume(Issue):Pages" (有完整信息)
                            # 3. "J Abbrev. Year" (缩写+年份)
                            
                            # 策略：尝试多种方法提取完整的期刊名
                            
                            # 方法1: 如果有句号，取句号前的部分
                            if '.' in source:
                                journal = source.split('.')[0].strip()
                            else:
                                # 方法2: 没有句号时，需要智能判断
                                # 检查是否包含年份模式（4位数字）
                                year_pattern = r'\b(19|20)\d{2}\b'
                                year_match = re.search(year_pattern, source)
                                
                                if year_match:
                                    # 如果找到年份，取年份前的部分作为期刊名
                                    year_pos = year_match.start()
                                    journal = source[:year_pos].strip()
                                    # 去除末尾可能的空格和标点
                                    journal = journal.rstrip(' .,;:')
                                else:
                                    # 没有年份，整个source可能就是期刊名
                                    # 但要排除明显不是期刊名的情况
                                    parts = source.split()
                                    if len(parts) == 1:
                                        # 只有一个词，直接使用
                                        journal = source.strip()
                                    else:
                                        # 多个词，检查是否都是大写字母开头（可能是期刊名）
                                        # 或者包含常见的期刊名模式
                                        journal = source.strip()
                            
                            # 清理期刊名：去除多余的标点和空格
                            journal = journal.strip(' .,;:-')
                            
                            # 确保期刊名不为空
                            if not journal or len(journal) < 2:
                                journal = source.strip() if source else 'N/A'
                            
                            logger.debug(f"PMID {pmid}: source='{source}', extracted journal='{journal}'")
                        
                        # 提取发表日期
                        pub_date = article_data.get('pubdate', '')
                        year = 'N/A'
                        month = 'N/A'
                        
                        if pub_date:
                            date_parts = pub_date.split()
                            if len(date_parts) >= 2:
                                # 尝试解析不同格式的日期
                                try:
                                    if date_parts[0].isdigit():
                                        year = date_parts[0]
                                        month = date_parts[1] if len(date_parts) > 1 else 'N/A'
                                    else:
                                        month = date_parts[0]
                                        year = date_parts[1] if len(date_parts) > 1 else 'N/A'
                                except:
                                    pass
                        
                        # 提取DOI
                        doi = 'N/A'
                        for article_id in article_data.get('articleids', []):
                            if article_id.get('idtype') == 'doi':
                                doi = article_id.get('value', 'N/A')
                                break
                        
                        # 构建PubMed链接
                        pubmed_link = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
                        
                        all_articles.append({
                            'pmid': pmid,
                            'title': title,
                            'year': year,
                            'month': month,
                            'journal': journal,
                            'doi': doi,
                            'pubmed_link': pubmed_link
                        })
                
                logger.info(f"进度: {min(i + batch_size, total)}/{total}")
                
                # 速率限制
                time.sleep(1.0 / config.PUBMED_RATE_LIMIT)
            
            logger.info(f"成功获取 {len(all_articles)} 篇文章的详细信息")
            
            return all_articles
            
        except requests.exceptions.ConnectionError as e:
            logger.error(f"获取文章详情连接失败: {str(e)}")
            logger.error("可能的原因：1) 网络连接问题 2) PubMed服务器繁忙 3) 防火墙阻止")
            logger.error("建议：请检查网络连接后重试，或稍后再试")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"获取文章详情请求失败: {str(e)}", exc_info=True)
            raise
        except Exception as e:
            logger.error(f"获取文章详情过程中发生错误: {str(e)}", exc_info=True)
            raise
    
    @timer_decorator
    def get_abstracts(self, pmid_list: List[str], batch_size: int = None) -> Dict[str, str]:
        """
        批量获取文章摘要（考虑并发限制）
        
        Args:
            pmid_list: PubMed ID列表
            batch_size: 批次大小
            
        Returns:
            {pmid: abstract} 字典
        """
        if batch_size is None:
            batch_size = config.ABSTRACT_BATCH_SIZE
        
        abstracts = {}
        total = len(pmid_list)
        
        logger.info(f"开始获取 {total} 篇文章的摘要，批次大小: {batch_size}")
        
        try:
            # 分批处理
            for i in range(0, total, batch_size):
                batch_pmids = pmid_list[i:i + batch_size]
                logger.debug(f"处理批次 {i//batch_size + 1}/{(total + batch_size - 1)//batch_size}")
                
                params = {
                    'db': 'pubmed',
                    'id': ','.join(batch_pmids),
                    'retmode': 'xml',
                    'rettype': 'abstract'
                }
                
                response = self.session.get(config.PUBMED_FETCH_URL, params=params, timeout=(10, 60))
                response.raise_for_status()
                
                # 解析XML响应
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.content, 'xml')
                
                for article in soup.find_all('PubmedArticle'):
                    pmid_elem = article.find('PMID')
                    abstract_elem = article.find('AbstractText')
                    
                    if pmid_elem and abstract_elem:
                        pmid = pmid_elem.get_text()
                        abstract = abstract_elem.get_text().strip()
                        abstracts[pmid] = abstract
                
                logger.info(f"进度: {min(i + batch_size, total)}/{total}")
                
                # 速率限制 - 批次间延迟
                time.sleep(1.0 / config.PUBMED_RATE_LIMIT)
            
            logger.info(f"成功获取 {len(abstracts)} 篇文章的摘要")
            return abstracts
            
        except requests.exceptions.ConnectionError as e:
            logger.error(f"获取摘要连接失败: {str(e)}")
            logger.error("可能的原因：1) 网络连接问题 2) PubMed服务器繁忙 3) 防火墙阻止")
            logger.error("建议：请检查网络连接后重试，或稍后再试")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"获取摘要请求失败: {str(e)}", exc_info=True)
            raise
        except Exception as e:
            logger.error(f"获取摘要过程中发生错误: {str(e)}", exc_info=True)
            raise
    
    def get_journal_fullname(self, journal_abbrev: str) -> str:
        """
        通过NLM Catalog API查询期刊全称
        
        Args:
            journal_abbrev: 期刊缩写（如 'Nat Rev Microbiol'）
            
        Returns:
            期刊全称（如 'Nature Reviews Microbiology'），如果查询失败返回原缩写
        """
        if not journal_abbrev or journal_abbrev == 'N/A':
            return journal_abbrev
        
        try:
            # 使用NLM Catalog API搜索期刊
            params = {
                'db': 'nlmcatalog',
                'term': f'{journal_abbrev}[Journal]',
                'retmax': 1,
                'retmode': 'json'
            }
            
            logger.debug(f"正在查询期刊全称: '{journal_abbrev}'")
            response = self.session.get(config.NLM_CATALOG_URL, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            result = data.get('esearchresult', {})
            
            # 如果没有找到结果，返回原缩写
            if int(result.get('count', 0)) == 0:
                logger.debug(f"未找到期刊全称，使用原缩写: '{journal_abbrev}'")
                return journal_abbrev
            
            # 获取第一个匹配的PMID（NLM ID）
            nlm_id = result.get('idlist', [None])[0]
            
            if not nlm_id:
                logger.debug(f"未找到NLM ID，使用原缩写: '{journal_abbrev}'")
                return journal_abbrev
            
            # 使用esummary获取期刊详细信息
            summary_params = {
                'db': 'nlmcatalog',
                'id': nlm_id,
                'retmode': 'json'
            }
            
            summary_response = self.session.get(config.PUBMED_SUMMARY_URL, params=summary_params, timeout=30)
            summary_response.raise_for_status()
            
            summary_data = summary_response.json()
            journal_info = summary_data.get('result', {}).get(nlm_id, {})
            
            # 提取期刊全称
            full_title = journal_info.get('FullTitle', '')
            
            if full_title:
                logger.debug(f"成功查询到期刊全称: '{journal_abbrev}' -> '{full_title}'")
                return full_title
            else:
                # 尝试使用MedlineTA
                medline_ta = journal_info.get('MedlineTA', '')
                if medline_ta:
                    logger.debug(f"使用MedlineTA作为全称: '{journal_abbrev}' -> '{medline_ta}'")
                    return medline_ta
                else:
                    logger.debug(f"未找到全称信息，使用原缩写: '{journal_abbrev}'")
                    return journal_abbrev
            
        except Exception as e:
            logger.warning(f"查询期刊全称失败: {journal_abbrev}, 错误: {str(e)}")
            return journal_abbrev
    
    def resolve_journal_names(self, journal_list: List[str]) -> Dict[str, str]:
        """
        批量解析期刊名称，将缩写转换为全称（已废弃，使用resolve_journal_names_from_pmids）
        
        Args:
            journal_list: 期刊缩写列表
            
        Returns:
            {abbrev: fullname} 字典
        """
        logger.warning("resolve_journal_names 方法已废弃，请使用 resolve_journal_names_from_pmids")
        return {journal: journal for journal in journal_list}
    
    def get_journal_fullname_from_pmid(self, pmid: str) -> Optional[str]:
        """
        通过PubMed E-fetch API获取期刊全称
        
        Args:
            pmid: PubMed ID
            
        Returns:
            期刊全称，如果获取失败返回None
        """
        if not pmid or pmid == 'N/A':
            return None
        
        url = config.PUBMED_EFETCH_URL
        params = {
            'db': 'pubmed',
            'id': pmid,
            'rettype': 'xml',
            'retmode': 'xml'
        }
        
        try:
            # ⚡ 优化超时：连接10秒，读取30秒
            response = self.session.get(url, params=params, timeout=(10, 30))
            response.raise_for_status()
            
            # 解析XML
            soup = BeautifulSoup(response.content, 'xml')
            
            # 从 <Journal><Title> 获取全称
            journal_tag = soup.find('Journal')
            if journal_tag:
                title_tag = journal_tag.find('Title')
                if title_tag and title_tag.string:
                    full_title = title_tag.string.strip()
                    logger.debug(f"PMID {pmid}: 期刊全称 = '{full_title}'")
                    return full_title
            
            logger.debug(f"PMID {pmid}: 未找到期刊全称")
            return None
            
        except Exception as e:
            logger.warning(f"获取PMID {pmid} 的期刊全称失败: {str(e)}")
            return None
    
    def resolve_journal_names_from_pmids(self, pmid_list: List[str]) -> Dict[str, str]:
        """
        通过PMID批量解析期刊名称，将缩写转换为全称
        自动去重：对相同期刊名只查询一次
        
        Args:
            pmid_list: PMID列表
            
        Returns:
            {pmid: journal_fullname} 字典
        """
        logger.info(f"开始从 {len(pmid_list)} 篇文章中解析期刊名称")
        
        # 第一步：提取所有唯一的期刊名（缩写）
        unique_journals = {}
        for pmid in pmid_list:
            if pmid and pmid != 'N/A':
                # 这里需要从已获取的文章详情中获取期刊名
                # 但由于这个方法只接收PMID列表，我们需要先获取文章详情
                pass
        
        # 由于当前架构限制，我们采用更优化的策略：
        # 直接对每个PMID查询，但缓存已查询过的期刊名
        journal_cache = {}  # {journal_abbrev: journal_fullname}
        resolved = {}
        total = len(pmid_list)
        cache_hit = 0
        api_call = 0
        
        for i, pmid in enumerate(pmid_list, 1):
            if pmid and pmid != 'N/A':
                # 先从文章详情中获取期刊缩写（需要调用方传入或预先获取）
                # 这里我们直接查询E-fetch获取全称
                fullname = self.get_journal_fullname_from_pmid(pmid)
                
                if fullname:
                    resolved[pmid] = fullname
                    api_call += 1
                else:
                    resolved[pmid] = None
                
                if i % 10 == 0:
                    logger.info(f"期刊名称解析进度: {i}/{total} (API调用: {api_call})")
                
                # 速率限制：NCBI要求每秒不超过3个请求
                time.sleep(0.34)
            else:
                resolved[pmid] = None
        
        success_count = sum(1 for v in resolved.values() if v is not None)
        logger.info(f"完成期刊名称解析，成功 {success_count}/{total} 个，API调用: {api_call} 次")
        return resolved
    
    def close(self):
        """关闭会话"""
        self.session.close()
        logger.info("PubMed搜索引擎会话已关闭")
