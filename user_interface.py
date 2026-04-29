"""
用户交互界面模块
"""
import sys
from typing import Tuple, Optional
from colorama import Fore, Style, init
from logger_config import logger

# 初始化colorama
init(autoreset=True)


class UserInterface:
    """用户交互界面类"""
    
    @staticmethod
    def display_welcome():
        """显示欢迎信息"""
        print("\n" + "="*70)
        print(Fore.CYAN + Style.BRIGHT + "欢迎使用通用文献下载工具")
        print(Style.NORMAL + "="*70)
        print(Fore.YELLOW + "功能说明:")
        print("  1. 搜索PubMed文献")
        print("  2. 筛选搜索结果")
        print("  3. 保存为Excel格式")
        print("  4. 自动匹配期刊IF和Rank")
        print("  5. 获取文献摘要")
        print("="*70 + "\n")
        logger.info("程序启动，显示欢迎界面")
    
    @staticmethod
    def get_search_keyword() -> str:
        """
        获取用户输入的搜索关键词
        
        Returns:
            搜索关键词字符串
        """
        try:
            keyword = input(Fore.GREEN + "请输入搜索关键词（支持PubMed所有搜索规则）: " + Style.RESET_ALL)
            keyword = keyword.strip()
            
            if not keyword:
                print(Fore.RED + "错误: 关键词不能为空！")
                return UserInterface.get_search_keyword()
            
            logger.info(f"用户输入关键词: {keyword}")
            return keyword
            
        except KeyboardInterrupt:
            print("\n" + Fore.YELLOW + "用户取消操作")
            sys.exit(0)
        except Exception as e:
            logger.error(f"获取关键词失败: {str(e)}")
            raise
    
    @staticmethod
    def get_article_type() -> Optional[str]:
        """
        获取文章类型选择
        
        Returns:
            文章类型 ('Research Article', 'Review') 或 None（全部）
        """
        try:
            print("\n" + Fore.CYAN + "请选择文章类型（可多选，用逗号分隔，直接回车表示全部）:")
            print("  1. Research Article")
            print("  2. Review")
            
            choice = input(Fore.GREEN + "请输入选项（如: 1 或 1,2）: " + Style.RESET_ALL)
            choice = choice.strip()
            
            if not choice:
                logger.info("用户选择: 全部文章类型")
                return None
            
            # 解析选择
            choices = [c.strip() for c in choice.split(',')]
            types = []
            
            for c in choices:
                if c == '1':
                    types.append('Research Article')
                elif c == '2':
                    types.append('Review')
            
            if not types:
                print(Fore.RED + "无效选择，将搜索全部类型")
                return None
            
            # 如果选择了多个，返回第一个（或者可以改为多次搜索）
            selected_type = types[0]
            if len(types) > 1:
                print(Fore.YELLOW + f"注意: 多选择时仅使用第一个选项: {selected_type}")
            
            logger.info(f"用户选择文章类型: {selected_type}")
            return selected_type
            
        except KeyboardInterrupt:
            print("\n" + Fore.YELLOW + "用户取消操作")
            sys.exit(0)
        except Exception as e:
            logger.error(f"获取文章类型失败: {str(e)}")
            raise
    
    @staticmethod
    def get_year_range() -> Tuple[Optional[int], Optional[int]]:
        """
        获取年份范围
        
        Returns:
            (起始年份, 结束年份) 元组，None表示不限制
        """
        try:
            print("\n" + Fore.CYAN + "请设置发表年份范围（直接回车表示不限制）:")
            
            year_start_input = input(Fore.GREEN + "起始年份: " + Style.RESET_ALL).strip()
            year_end_input = input(Fore.GREEN + "结束年份: " + Style.RESET_ALL).strip()
            
            year_start = None
            year_end = None
            
            if year_start_input:
                try:
                    year_start = int(year_start_input)
                    if year_start < 1900 or year_start > 3000:
                        raise ValueError
                except ValueError:
                    print(Fore.RED + "无效的起始年份，将不限制")
                    year_start = None
            
            if year_end_input:
                try:
                    year_end = int(year_end_input)
                    if year_end < 1900 or year_end > 3000:
                        raise ValueError
                except ValueError:
                    print(Fore.RED + "无效的结束年份，将不限制")
                    year_end = None
            
            if year_start and year_end and year_start > year_end:
                print(Fore.YELLOW + "警告: 起始年份大于结束年份，将自动交换")
                year_start, year_end = year_end, year_start
            
            logger.info(f"用户设置年份范围: {year_start} - {year_end}")
            return year_start, year_end
            
        except KeyboardInterrupt:
            print("\n" + Fore.YELLOW + "用户取消操作")
            sys.exit(0)
        except Exception as e:
            logger.error(f"获取年份范围失败: {str(e)}")
            raise
    
    @staticmethod
    def display_search_results(count: int):
        """
        显示搜索结果数量
        
        Args:
            count: 搜索结果数量
        """
        print("\n" + "="*70)
        print(Fore.GREEN + Style.BRIGHT + f"搜索完成！共找到 {count} 条结果")
        print("="*70)
        
        try:
            input(Fore.YELLOW + "按回车键继续...")
        except KeyboardInterrupt:
            print("\n" + Fore.YELLOW + "用户取消操作")
            sys.exit(0)
        
        logger.info(f"显示搜索结果: {count} 条")
    
    @staticmethod
    def ask_save_results() -> bool:
        """
        询问是否保存搜索结果
        
        Returns:
            True表示保存，False表示不保存
        """
        try:
            print("\n" + Fore.CYAN + "是否保存搜索结果到Excel？")
            choice = input(Fore.GREEN + "请输入 (y/n): " + Style.RESET_ALL).strip().lower()
            
            should_save = choice in ['y', 'yes', '是']
            logger.info(f"用户选择保存结果: {should_save}")
            return should_save
            
        except KeyboardInterrupt:
            print("\n" + Fore.YELLOW + "用户取消操作")
            sys.exit(0)
        except Exception as e:
            logger.error(f"询问保存失败: {str(e)}")
            raise
    
    @staticmethod
    def ask_continue_research() -> bool:
        """
        询问是否继续研究（获取摘要）
        
        Returns:
            True表示继续，False表示停止
        """
        try:
            print("\n" + Fore.CYAN + "="*70)
            print("是否继续研究（获取文献摘要）？")
            print("注意: 这将访问PubMed获取每篇文章的摘要，可能需要较长时间")
            print("="*70)
            
            choice = input(Fore.GREEN + "请输入 (y/n): " + Style.RESET_ALL).strip().lower()
            
            should_continue = choice in ['y', 'yes', '是']
            logger.info(f"用户选择继续研究: {should_continue}")
            return should_continue
            
        except KeyboardInterrupt:
            print("\n" + Fore.YELLOW + "用户取消操作")
            sys.exit(0)
        except Exception as e:
            logger.error(f"询问继续研究失败: {str(e)}")
            raise
    
    @staticmethod
    def ask_match_if_rank() -> bool:
        """
        询问是否匹配期刊IF和Rank
        
        Returns:
            True表示匹配，False表示跳过
        """
        try:
            print("\n" + Fore.CYAN + "="*70)
            print("是否匹配期刊IF和Rank数据？")
            print("说明:")
            print("  - 选择 'y': 将查询每篇文章的期刊全称，并匹配IF和Rank（需要较长时间）")
            print("  - 选择 'n': 跳过此步骤，直接完成（速度更快）")
            print("="*70)
            
            choice = input(Fore.GREEN + "请输入 (y/n): " + Style.RESET_ALL).strip().lower()
            
            should_match = choice in ['y', 'yes', '是']
            logger.info(f"用户选择匹配IF和Rank: {should_match}")
            return should_match
            
        except KeyboardInterrupt:
            print("\n" + Fore.YELLOW + "用户取消操作")
            sys.exit(0)
        except Exception as e:
            logger.error(f"询问IF/Rank匹配失败: {str(e)}")
            raise
    
    @staticmethod
    def ask_continue_or_stop() -> bool:
        """
        询问是否继续运行新的搜索
        
        Returns:
            True表示继续，False表示退出
        """
        try:
            print("\n" + Fore.CYAN + "="*70)
            print("是否开始新的文献搜索？")
            print("="*70)
            
            choice = input(Fore.GREEN + "请输入 (y/n): " + Style.RESET_ALL).strip().lower()
            
            should_continue = choice in ['y', 'yes', '是']
            logger.info(f"用户选择继续运行: {should_continue}")
            return should_continue
            
        except KeyboardInterrupt:
            print("\n" + Fore.YELLOW + "\n感谢使用，再见！")
            return False
        except Exception as e:
            logger.error(f"询问继续运行失败: {str(e)}")
            raise
    
    @staticmethod
    def display_progress(message: str):
        """
        显示进度信息
        
        Args:
            message: 进度消息
        """
        print(Fore.BLUE + f"\r{message}" + Style.RESET_ALL, end='', flush=True)
    
    @staticmethod
    def display_success(message: str):
        """
        显示成功信息
        
        Args:
            message: 成功消息
        """
        print(Fore.GREEN + f"\n✓ {message}" + Style.RESET_ALL)
    
    @staticmethod
    def display_error(message: str):
        """
        显示错误信息
        
        Args:
            message: 错误消息
        """
        print(Fore.RED + f"\n✗ 错误: {message}" + Style.RESET_ALL)
    
    @staticmethod
    def display_info(message: str):
        """
        显示一般信息
        
        Args:
            message: 信息消息
        """
        print(Fore.YELLOW + f"\nℹ {message}" + Style.RESET_ALL)
