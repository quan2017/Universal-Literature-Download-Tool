"""
Excel数据处理模块
"""
import pandas as pd
import os
from datetime import datetime
from typing import List, Dict, Optional
from logger_config import logger
import config
from performance import timer_decorator


class ExcelProcessor:
    """Excel数据处理类"""
    
    def __init__(self):
        logger.info("Excel处理器初始化完成")
    
    @staticmethod
    @timer_decorator
    def save_search_results(articles: List[Dict], 
                           keyword: str,
                           article_type: Optional[str],
                           year_start: Optional[int],
                           year_end: Optional[int],
                           filename: Optional[str] = None) -> str:
        """
        保存搜索结果到Excel
        
        Args:
            articles: 文章信息列表
            keyword: 搜索关键词
            article_type: 文章类型
            year_start: 起始年份
            year_end: 结束年份
            filename: 文件名（可选）
            
        Returns:
            保存的文件路径
        """
        try:
            if not articles:
                logger.warning("没有文章数据可保存")
                return ""
            
            # 生成文件名
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"Download_{timestamp}.xlsx"
            
            filepath = os.path.join(config.OUTPUT_DIR, filename)
            
            # 准备数据
            data = []
            for idx, article in enumerate(articles, 1):
                row = {
                    '序号': idx,
                    '标题': article.get('title', 'N/A'),
                    '发表年份': article.get('year', 'N/A'),
                    '发表月份': article.get('month', 'N/A'),
                    'Journal': article.get('journal', 'N/A'),
                    'DOI': article.get('doi', 'N/A'),
                    'PubMed链接': article.get('pubmed_link', 'N/A')
                }
                data.append(row)
            
            # 创建DataFrame
            df = pd.DataFrame(data, columns=config.SEARCH_RESULT_COLUMNS)
            
            # 添加搜索元数据到另一个sheet
            metadata = {
                '搜索关键词': [keyword],
                '文章类型': [article_type or '全部'],
                '起始年份': [year_start or '不限'],
                '结束年份': [year_end or '不限'],
                '搜索日期': [datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                '搜索结果数目': [len(articles)]
            }
            df_metadata = pd.DataFrame(metadata)
            
            # 保存到Excel
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='搜索结果', index=False)
                df_metadata.to_excel(writer, sheet_name='搜索信息', index=False)
            
            logger.info(f"搜索结果已保存到: {filepath}")
            logger.info(f"共保存 {len(articles)} 条记录")
            
            return filepath
            
        except Exception as e:
            logger.error(f"保存搜索结果失败: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    @timer_decorator
    def load_journal_if_data() -> pd.DataFrame:
        """
        加载期刊IF和Rank数据
        
        Returns:
            DataFrame包含期刊IF和Rank信息
        """
        try:
            if not os.path.exists(config.JOURNAL_IF_FULLNAME_FILE):
                logger.error(f"期刊IF文件不存在: {config.JOURNAL_IF_FULLNAME_FILE}")
                raise FileNotFoundError(f"找不到文件: {config.JOURNAL_IF_FULLNAME_FILE}")
            
            logger.info(f"正在加载期刊IF数据: {config.JOURNAL_IF_FULLNAME_FILE}")
            
            # 读取Excel文件
            df = pd.read_excel(config.JOURNAL_IF_FULLNAME_FILE, engine='openpyxl')
            
            logger.info(f"成功加载 {len(df)} 条期刊IF数据")
            logger.debug(f"期刊IF数据列: {df.columns.tolist()}")
            
            return df
            
        except Exception as e:
            logger.error(f"加载期刊IF数据失败: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    @timer_decorator
    def match_and_add_if_rank(filepath: str) -> str:
        """
        匹配期刊IF和Rank并添加到Excel
        
        Args:
            filepath: 搜索结果Excel文件路径
            
        Returns:
            更新后的文件路径
        """
        try:
            logger.info(f"开始匹配期刊IF和Rank数据: {filepath}")
            
            # 读取搜索结果
            df_results = pd.read_excel(filepath, sheet_name='搜索结果', engine='openpyxl')
            
            # 读取期刊IF数据（全称版本）
            df_if = ExcelProcessor.load_journal_if_data()
            
            # 标准化期刊名称进行匹配（去除空格、转小写）
            df_results['Journal_normalized'] = df_results['Journal'].astype(str).str.strip().str.lower()
            
            # 尝试找到期刊IF数据中的Journal列名
            journal_col = None
            for col in df_if.columns:
                if 'journal' in col.lower() or '杂志' in col.lower():
                    journal_col = col
                    break
            
            if journal_col is None:
                logger.warning("在期刊IF文件中未找到Journal列，使用第一列")
                journal_col = df_if.columns[0]
            
            # 标准化期刊IF数据中的期刊名称
            df_if['Journal_normalized'] = df_if[journal_col].astype(str).str.strip().str.lower()
            
            # 找到IF和Rank列
            if_col = None
            rank_col = None
            for col in df_if.columns:
                col_lower = col.lower()
                if 'if' in col_lower or '影响因子' in col_lower:
                    if_col = col
                elif 'rank' in col_lower or '排名' in col_lower:
                    rank_col = col
            
            if if_col is None:
                logger.warning("未找到IF列")
                if_col = df_if.columns[1] if len(df_if.columns) > 1 else df_if.columns[0]
            
            if rank_col is None:
                logger.warning("未找到Rank列")
                rank_col = df_if.columns[2] if len(df_if.columns) > 2 else df_if.columns[0]
            
            logger.info(f"使用匹配列 - Journal: {journal_col}, IF: {if_col}, Rank: {rank_col}")
            
            # 检查并处理Excel结果中的重复PMID
            if 'PubMed链接' in df_results.columns:
                pmid_counts = df_results['PubMed链接'].value_counts()
                duplicate_pmids = pmid_counts[pmid_counts > 1]
                if len(duplicate_pmids) > 0:
                    logger.warning(f"Excel中发现 {len(duplicate_pmids)} 个重复PMID")
                    logger.info(f"重复情况：{dict(duplicate_pmids.head(5))}")  # 只显示前5个
                    # 保留第一个出现的记录，删除后续重复
                    df_results = df_results.drop_duplicates(subset='PubMed链接', keep='first')
                    logger.info(f"去重后Excel剩余 {len(df_results)} 条记录")
            
            # 检查并处理IF数据库中的重复期刊名
            duplicate_count = df_if['Journal_normalized'].duplicated().sum()
            if duplicate_count > 0:
                logger.warning(f"IF数据库中发现 {duplicate_count} 个重复期刊名，保留最后一个")
                # 保留最后一个记录（通常更新的数据在后面）
                df_if = df_if.drop_duplicates(subset='Journal_normalized', keep='last')
                logger.info(f"去重后IF数据库剩余 {len(df_if)} 条记录")
            
            # 创建期刊名称映射字典以提高匹配效率
            journal_to_if = dict(zip(df_if['Journal_normalized'], df_if[if_col]))
            journal_to_rank = dict(zip(df_if['Journal_normalized'], df_if[rank_col]))
            
            # 执行匹配
            matched_count = 0
            if_values = []
            rank_values = []
            
            for idx, row in df_results.iterrows():
                original_journal = row['Journal']
                journal_norm = row['Journal_normalized']
                
                # 处理NaN值和空值
                if pd.isna(journal_norm) or not isinstance(journal_norm, str):
                    logger.debug(f"跳过无效期刊名: PMID={original_journal}")
                    if_values.append('N/A')
                    rank_values.append('N/A')
                    continue
                
                # 确保是字符串类型
                journal_norm = str(journal_norm).strip()
                
                # 直接使用期刊名进行精确匹配（应该是全称）
                if journal_norm in journal_to_if:
                    if_val = journal_to_if[journal_norm]
                    rank_val = journal_to_rank[journal_norm]
                    if_values.append(if_val)
                    rank_values.append(rank_val)
                    matched_count += 1
                    logger.debug(f"✓ 精确匹配成功: '{original_journal}' -> IF={if_val}, Rank={rank_val}")
                else:
                    # 未找到匹配，标记为N/A
                    if_values.append('N/A')
                    rank_values.append('N/A')
                    logger.debug(f"✗ 未找到匹配: Journal='{original_journal}' (normalized='{journal_norm}')")
            
            # 添加新列
            df_results['IF'] = if_values
            df_results['Rank'] = rank_values
            
            # 删除临时列
            df_results.drop('Journal_normalized', axis=1, inplace=True)
            
            # 重新排列列顺序（根据实际存在的列动态调整）
            available_columns = list(df_results.columns)
            
            # 基础列（一定存在）
            base_columns = ['序号', '标题', '发表年份', '发表月份', 'Journal', 'DOI', 'PubMed链接']
            
            # 可选列
            optional_columns = ['IF', 'Rank', 'Abstract']
            
            # 构建最终列顺序：基础列 + 存在的可选列
            final_columns = []
            for col in base_columns + optional_columns:
                if col in available_columns:
                    final_columns.append(col)
            
            # 添加可能存在的其他列（如果有的话）
            for col in available_columns:
                if col not in final_columns:
                    final_columns.append(col)
            
            df_results = df_results[final_columns]
            
            # 保存更新后的结果
            with pd.ExcelWriter(filepath, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df_results.to_excel(writer, sheet_name='搜索结果', index=False)
            
            logger.info(f"IF和Rank匹配完成，成功匹配 {matched_count}/{len(df_results)} 条记录")
            logger.info(f"更新后的文件: {filepath}")
            
            return filepath
            
        except Exception as e:
            logger.error(f"匹配IF和Rank失败: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    @timer_decorator
    def update_journal_names_in_excel(filepath: str, articles: List[Dict]) -> str:
        """
        更新Excel文件中的期刊名称为全称
        
        Args:
            filepath: Excel文件路径
            articles: 文章列表（包含更新后的期刊全称）
            
        Returns:
            更新后的文件路径
        """
        try:
            logger.info(f"开始更新Excel中的期刊名称: {filepath}")
            
            # 读取现有数据
            df_results = pd.read_excel(filepath, sheet_name='搜索结果', engine='openpyxl')
            
            # 创建PMID到期刊名的映射
            journal_mapping = {}
            for article in articles:
                pmid = article['pmid']
                journal = article['journal']
                if pmid != 'N/A' and journal != 'N/A':
                    journal_mapping[pmid] = journal
            
            # 从PubMed链接提取PMID并更新期刊名
            updated_count = 0
            new_journals = []
            for idx, row in df_results.iterrows():
                link = row['PubMed链接']
                if isinstance(link, str) and 'pubmed.ncbi.nlm.nih.gov' in link:
                    pmid = link.rstrip('/').split('/')[-1]
                    if pmid in journal_mapping:
                        new_journals.append(journal_mapping[pmid])
                        updated_count += 1
                    else:
                        new_journals.append(row['Journal'])
                else:
                    new_journals.append(row['Journal'])
            
            # 更新Journal列
            df_results['Journal'] = new_journals
            
            # 保存更新后的结果
            with pd.ExcelWriter(filepath, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df_results.to_excel(writer, sheet_name='搜索结果', index=False)
            
            logger.info(f"期刊名称更新完成，共更新 {updated_count} 条记录")
            logger.info(f"更新后的文件: {filepath}")
            
            return filepath
            
        except Exception as e:
            logger.error(f"更新期刊名称失败: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    @timer_decorator
    def add_abstracts_to_excel(filepath: str, abstracts: Dict[str, str]) -> str:
        """
        将摘要添加到Excel
        
        Args:
            filepath: Excel文件路径
            abstracts: {pmid: abstract} 字典
            
        Returns:
            更新后的文件路径
        """
        try:
            logger.info(f"开始添加摘要到Excel: {filepath}")
            
            # 读取现有数据
            df_results = pd.read_excel(filepath, sheet_name='搜索结果', engine='openpyxl')
            
            # 从PubMed链接提取PMID
            pmids = []
            for link in df_results['PubMed链接']:
                if isinstance(link, str) and 'pubmed.ncbi.nlm.nih.gov' in link:
                    pmid = link.rstrip('/').split('/')[-1]
                    pmids.append(pmid)
                else:
                    pmids.append('N/A')
            
            # 添加摘要
            abstract_list = []
            matched_count = 0
            for pmid in pmids:
                if pmid in abstracts:
                    abstract_list.append(abstracts[pmid])
                    matched_count += 1
                else:
                    abstract_list.append('N/A')
            
            df_results['Abstract'] = abstract_list
            
            # 重新排列列顺序（根据实际存在的列动态调整）
            # 检查哪些列存在
            available_columns = list(df_results.columns)
            
            # 基础列（一定存在）
            base_columns = ['序号', '标题', '发表年份', '发表月份', 'Journal', 'DOI', 'PubMed链接']
            
            # 可选列
            optional_columns = ['IF', 'Rank', 'Abstract']
            
            # 构建最终列顺序：基础列 + 存在的可选列
            final_columns = []
            for col in base_columns + optional_columns:
                if col in available_columns:
                    final_columns.append(col)
            
            # 添加可能存在的其他列（如果有的话）
            for col in available_columns:
                if col not in final_columns:
                    final_columns.append(col)
            
            df_results = df_results[final_columns]
            
            # 保存更新后的结果
            with pd.ExcelWriter(filepath, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df_results.to_excel(writer, sheet_name='搜索结果', index=False)
            
            logger.info(f"摘要添加完成，成功匹配 {matched_count}/{len(df_results)} 条记录")
            logger.info(f"最终文件: {filepath}")
            
            return filepath
            
        except Exception as e:
            logger.error(f"添加摘要失败: {str(e)}", exc_info=True)
            raise
