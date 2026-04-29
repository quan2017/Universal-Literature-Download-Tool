"""
通用文献下载工具 - 主程序
"""
import sys
import traceback
import os
import requests
import pandas as pd
from colorama import Fore
from pubmed_search import PubMedSearcher
from excel_processor import ExcelProcessor
from user_interface import UserInterface
from logger_config import logger

# 启动日志（用于排查无窗口模式的问题）
def write_startup_log(message):
    """写入启动日志到exe同目录"""
    try:
        if getattr(sys, 'frozen', False):
            # 打包后的exe，日志写在exe所在目录
            exe_dir = os.path.dirname(sys.executable)
            log_file = os.path.join(exe_dir, 'startup_log.txt')
        else:
            # 开发环境
            log_file = 'startup_log.txt'
        
        with open(log_file, 'a', encoding='utf-8') as f:
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            f.write(f"[{timestamp}] {message}\n")
    except:
        pass


def main_workflow():
    """
    主工作流程
    """
    ui = UserInterface()
    searcher = PubMedSearcher()
    processor = ExcelProcessor()
    
    try:
        # 显示欢迎信息
        ui.display_welcome()
        
        # 步骤1: 获取搜索关键词
        keyword = ui.get_search_keyword()
        
        # 步骤2: 获取筛选条件
        article_type = ui.get_article_type()
        year_start, year_end = ui.get_year_range()
        
        # 步骤3: 执行搜索
        print("\n" + "="*70)
        print("正在搜索PubMed...")
        print("="*70)
        
        pmid_list = searcher.search_articles(
            keyword=keyword,
            article_type=article_type,
            year_start=year_start,
            year_end=year_end
        )
        
        if not pmid_list:
            ui.display_error("未找到任何结果，请尝试其他关键词或筛选条件")
            return
        
        # 步骤4: 获取文章详细信息
        print("\n正在获取文章详细信息...")
        articles = searcher.get_article_details(pmid_list)
        
        # 显示搜索结果
        ui.display_search_results(len(articles))
        
        # 步骤5: 询问是否保存
        if not ui.ask_save_results():
            ui.display_info("已取消保存")
            return
        
        # 步骤6: 保存搜索结果
        filepath = processor.save_search_results(
            articles=articles,
            keyword=keyword,
            article_type=article_type,
            year_start=year_start,
            year_end=year_end
        )
        
        ui.display_success(f"搜索结果已保存到: {filepath}")
        
        # 步骤7: 询问是否匹配IF和Rank
        if ui.ask_match_if_rank():
            print("\n正在查询期刊全称（这可能需要几分钟）...")
            try:
                # 提取所有唯一的PMID（去重）
                unique_pmids = list(dict.fromkeys([article['pmid'] for article in articles if article['pmid'] != 'N/A']))
                total_articles = len(articles)
                unique_count = len(unique_pmids)
                
                logger.info(f"总文章数: {total_articles}, 唯一PMID数: {unique_count}")
                if total_articles != unique_count:
                    logger.info(f"检测到 {total_articles - unique_count} 个重复PMID，已自动去重")
                
                # 批量查询期刊全称
                journal_mapping = searcher.resolve_journal_names_from_pmids(unique_pmids)
                
                # 更新articles中的期刊名为全称（在内存中更新）
                updated_count = 0
                for article in articles:
                    pmid = article['pmid']
                    if pmid in journal_mapping and journal_mapping[pmid]:
                        article['journal'] = journal_mapping[pmid]
                        updated_count += 1
                
                logger.info(f"成功更新 {updated_count} 篇文章的期刊名称为全称")
                ui.display_success(f"期刊名称解析完成，{updated_count} 篇已更新为全称")
                
                # ⚠️ 重要：将更新后的期刊全称保存到文件中
                print("\n正在更新文件中的期刊名称...")
                filepath = processor.update_journal_names_in_excel(filepath, articles)
                ui.display_success("期刊名称已更新到文件")
                
            except Exception as e:
                ui.display_error(f"期刊名称解析失败: {str(e)}")
                logger.error(f"期刊名称解析失败: {traceback.format_exc()}")
            
            # 步骤8: 匹配IF和Rank（使用全称精确匹配）
            print("\n正在匹配期刊IF和Rank数据...")
            try:
                filepath = processor.match_and_add_if_rank(filepath)
                ui.display_success("IF和Rank匹配完成")
            except Exception as e:
                ui.display_error(f"IF和Rank匹配失败: {str(e)}")
                logger.error(f"IF和Rank匹配失败: {traceback.format_exc()}")
        else:
            ui.display_info("已跳过IF和Rank匹配")
            logger.info("用户选择跳过IF和Rank匹配")
        
        # 步骤9: 询问是否继续研究（获取摘要）
        if ui.ask_continue_research():
            print("\n正在获取文献摘要（这可能需要几分钟）...")
            
            try:
                # 提取PMID列表
                pmids_for_abstract = [article['pmid'] for article in articles]
                
                # 批量获取摘要
                abstracts = searcher.get_abstracts(pmids_for_abstract)
                
                # 将摘要添加到Excel
                filepath = processor.add_abstracts_to_excel(filepath, abstracts)
                
                ui.display_success("摘要获取完成！")
                
                # 根据是否执行了IF匹配，显示不同的提示
                if 'IF' in pd.read_excel(filepath, sheet_name='搜索结果', engine='openpyxl').columns:
                    ui.display_info(f"最终文件位置: {filepath}（含IF、Rank和Abstract）")
                else:
                    ui.display_info(f"最终文件位置: {filepath}（含Abstract，不含IF和Rank）")
                
            except Exception as e:
                ui.display_error(f"获取摘要失败: {str(e)}")
                logger.error(f"获取摘要失败: {traceback.format_exc()}")
        
        else:
            # 根据是否执行了IF匹配，显示不同的提示
            if 'IF' in pd.read_excel(filepath, sheet_name='搜索结果', engine='openpyxl').columns:
                ui.display_info(f"文件已保存: {filepath}（含IF和Rank）")
            else:
                ui.display_info(f"文件已保存: {filepath}（不含IF和Rank）")
    
    except KeyboardInterrupt:
        print("\n" + ui.display_info("用户中断操作"))
    except requests.exceptions.ConnectionError as e:
        ui.display_error("网络连接失败！")
        print(Fore.YELLOW + "\n可能的原因：")
        print("  1. 网络连接不稳定或中断")
        print("  2. PubMed服务器暂时不可用")
        print("  3. 防火墙或代理阻止了连接")
        print("  4. API请求过于频繁被限流（请稍后再试）")
        print("\n建议的解决方案：")
        print("  1. 检查您的网络连接是否正常")
        print("  2. 尝试访问 https://pubmed.ncbi.nlm.nih.gov 确认PubMed可访问")
        print("  3. 如果使用代理，请配置代理设置")
        print("  4. 等待几分钟后重试")
        logger.error(f"网络连接错误: {traceback.format_exc()}")
    except Exception as e:
        ui.display_error(f"程序运行出错: {str(e)}")
        logger.error(f"主流程错误: {traceback.format_exc()}")
    finally:
        searcher.close()
        
        # 强制垃圾回收，释放资源
        import gc
        gc.collect()


def main():
    """
    主函数 - 支持循环运行
    """
    import time  # 用于冷却时间
    import gc    # 用于垃圾回收
    
    run_count = 0
    try:
        while True:
            run_count += 1
            if run_count > 1:
                logger.info(f"开始第 {run_count} 次搜索")
            
            main_workflow()
            
            # 强制垃圾回收，释放资源
            gc.collect()
            logger.info("资源已清理")
            
            # 询问是否继续
            ui = UserInterface()
            if not ui.ask_continue_or_stop():
                print(Fore.CYAN + "\n感谢使用通用文献下载工具，再见！")
                logger.info("程序正常退出")
                break
            
            # ⚠️ 添加冷却时间，避免PubMed API限流
            print("\n" + "="*70)
            print("等待5秒后继续下一次搜索（避免API限流）...")
            print("="*70 + "\n")
            time.sleep(5)
    
    except Exception as e:
        logger.critical(f"程序严重错误: {traceback.format_exc()}")
        sys.exit(1)


if __name__ == "__main__":
    write_startup_log("=" * 70)
    write_startup_log("程序启动")
    write_startup_log(f"Python版本: {sys.version}")
    write_startup_log(f"是否打包: {getattr(sys, 'frozen', False)}")
    
    if getattr(sys, 'frozen', False):
        write_startup_log(f"exe路径: {sys.executable}")
        write_startup_log(f"exe目录: {os.path.dirname(sys.executable)}")
        write_startup_log(f"临时目录: {getattr(sys, '_MEIPASS', 'N/A')}")
    
    try:
        write_startup_log("开始导入模块...")
        write_startup_log("导入requests...")
        import requests
        write_startup_log("导入pandas...")
        import pandas as pd
        write_startup_log("导入colorama...")
        from colorama import Fore
        write_startup_log("导入自定义模块...")
        from pubmed_search import PubMedSearcher
        write_startup_log("  - PubMedSearcher 导入成功")
        from excel_processor import ExcelProcessor
        write_startup_log("  - ExcelProcessor 导入成功")
        from user_interface import UserInterface
        write_startup_log("  - UserInterface 导入成功")
        from logger_config import logger
        write_startup_log("  - logger 导入成功")
        write_startup_log("所有模块导入成功！")
        write_startup_log("调用main()函数...")
        main()
        write_startup_log("程序正常退出")
    except Exception as e:
        error_msg = f"程序启动失败: {str(e)}\n{traceback.format_exc()}"
        write_startup_log(error_msg)
        # 也写入一个明显的错误文件
        try:
            if getattr(sys, 'frozen', False):
                error_file = os.path.join(os.path.dirname(sys.executable), 'ERROR_LOG.txt')
            else:
                error_file = 'ERROR_LOG.txt'
            with open(error_file, 'w', encoding='utf-8') as f:
                f.write(error_msg)
        except:
            pass
