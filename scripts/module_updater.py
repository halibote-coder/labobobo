"""
模块更新脚本
用于独立更新和部署业务模块
"""

import os
import shutil
import logging
from datetime import datetime
from typing import List, Dict

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ModuleUpdater:
    """模块更新器"""

    def __init__(self, modules_path: str = 'modules'):
        """
        初始化模块更新器

        Args:
            modules_path: 模块目录路径
        """
        self.modules_path = modules_path
        self.backup_path = os.path.join(modules_path, '.backups')

    def backup_module(self, module_name: str) -> bool:
        """
        备份模块

        Args:
            module_name: 模块名称

        Returns:
            是否成功
        """
        try:
            module_path = os.path.join(self.modules_path, module_name)

            if not os.path.exists(module_path):
                logger.error(f"模块不存在: {module_name}")
                return False

            os.makedirs(self.backup_path, exist_ok=True)

            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_name = f"{module_name}_{timestamp}"
            backup_path = os.path.join(self.backup_path, backup_name)

            shutil.copytree(module_path, backup_path)
            logger.info(f"备份模块: {module_name} -> {backup_path}")

            return True

        except Exception as e:
            logger.error(f"备份模块失败: {module_name}, 错误: {e}", exc_info=True)
            return False

    def restore_module(self, module_name: str, backup_name: str = None) -> bool:
        """
        恢复模块

        Args:
            module_name: 模块名称
            backup_name: 备份名称，如果不指定则使用最新的备份

        Returns:
            是否成功
        """
        try:
            module_path = os.path.join(self.modules_path, module_name)

            if not os.path.exists(module_path):
                logger.error(f"模块不存在: {module_name}")
                return False

            if backup_name is None:
                backups = self.list_backups(module_name)
                if not backups:
                    logger.error(f"没有找到模块 {module_name} 的备份")
                    return False
                backup_name = backups[0]

            backup_path = os.path.join(self.backup_path, backup_name)

            if not os.path.exists(backup_path):
                logger.error(f"备份不存在: {backup_path}")
                return False

            shutil.rmtree(module_path)
            shutil.copytree(backup_path, module_path)

            logger.info(f"恢复模块: {module_name} <- {backup_path}")
            return True

        except Exception as e:
            logger.error(f"恢复模块失败: {module_name}, 错误: {e}", exc_info=True)
            return False

    def list_backups(self, module_name: str) -> List[str]:
        """
        列出模块的所有备份

        Args:
            module_name: 模块名称

        Returns:
            备份名称列表
        """
        backups = []

        if not os.path.exists(self.backup_path):
            return backups

        for item in os.listdir(self.backup_path):
            if item.startswith(f"{module_name}_"):
                backups.append(item)

        backups.sort(reverse=True)
        return backups

    def delete_backup(self, backup_name: str) -> bool:
        """
        删除备份

        Args:
            backup_name: 备份名称

        Returns:
            是否成功
        """
        try:
            backup_path = os.path.join(self.backup_path, backup_name)

            if not os.path.exists(backup_path):
                logger.error(f"备份不存在: {backup_path}")
                return False

            shutil.rmtree(backup_path)
            logger.info(f"删除备份: {backup_path}")
            return True

        except Exception as e:
            logger.error(f"删除备份失败: {backup_name}, 错误: {e}", exc_info=True)
            return False

    def update_module(self, module_name: str, source_path: str, backup: bool = True) -> bool:
        """
        更新模块

        Args:
            module_name: 模块名称
            source_path: 源代码路径
            backup: 是否备份

        Returns:
            是否成功
        """
        try:
            if backup:
                if not self.backup_module(module_name):
                    logger.error(f"备份模块失败，取消更新: {module_name}")
                    return False

            module_path = os.path.join(self.modules_path, module_name)

            if os.path.exists(module_path):
                shutil.rmtree(module_path)

            shutil.copytree(source_path, module_path)

            logger.info(f"更新模块: {module_name} <- {source_path}")
            return True

        except Exception as e:
            logger.error(f"更新模块失败: {module_name}, 错误: {e}", exc_info=True)
            return False

    def reload_module(self, module_name: str) -> bool:
        """
        重新加载模块（需要重启应用）

        Args:
            module_name: 模块名称

        Returns:
            是否成功
        """
        logger.info(f"重新加载模块: {module_name}")
        logger.info("请重启应用以使更改生效")
        return True

    def get_module_info(self, module_name: str) -> Dict:
        """
        获取模块信息

        Args:
            module_name: 模块名称

        Returns:
            模块信息
        """
        try:
            module_path = os.path.join(self.modules_path, module_name)
            config_path = os.path.join(module_path, 'config.py')

            if not os.path.exists(config_path):
                return {}

            with open(config_path, 'r', encoding='utf-8') as f:
                content = f.read()

            info = {
                'name': module_name,
                'path': module_path,
                'exists': True
            }

            if 'version' in content:
                start = content.find("'version': '") + len("'version': '")
                end = content.find("'", start)
                if end > start:
                    info['version'] = content[start:end]

            if 'description' in content:
                start = content.find("'description': '") + len("'description': '")
                end = content.find("'", start)
                if end > start:
                    info['description'] = content[start:end]

            return info

        except Exception as e:
            logger.error(f"获取模块信息失败: {module_name}, 错误: {e}", exc_info=True)
            return {
                'name': module_name,
                'exists': False
            }

    def list_modules(self) -> List[Dict]:
        """
        列出所有模块

        Returns:
            模块信息列表
        """
        modules = []

        if not os.path.exists(self.modules_path):
            return modules

        for item in os.listdir(self.modules_path):
            module_path = os.path.join(self.modules_path, item)

            if not os.path.isdir(module_path):
                continue

            init_file = os.path.join(module_path, '__init__.py')
            config_file = os.path.join(module_path, 'config.py')

            if not os.path.exists(init_file) or not os.path.exists(config_file):
                continue

            module_info = self.get_module_info(item)
            modules.append(module_info)

        return modules


def create_module_updater(modules_path: str = 'modules') -> ModuleUpdater:
    """
    创建模块更新器实例

    Args:
        modules_path: 模块目录路径

    Returns:
        ModuleUpdater实例
    """
    return ModuleUpdater(modules_path)


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='模块更新工具')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    list_parser = subparsers.add_parser('list', help='列出所有模块')
    list_parser.add_argument('--module', help='模块名称')

    backup_parser = subparsers.add_parser('backup', help='备份模块')
    backup_parser.add_argument('module', help='模块名称')

    restore_parser = subparsers.add_parser('restore', help='恢复模块')
    restore_parser.add_argument('module', help='模块名称')
    restore_parser.add_argument('--backup', help='备份名称')

    update_parser = subparsers.add_parser('update', help='更新模块')
    update_parser.add_argument('module', help='模块名称')
    update_parser.add_argument('source', help='源代码路径')
    update_parser.add_argument('--no-backup', action='store_true', help='不备份')

    reload_parser = subparsers.add_parser('reload', help='重新加载模块')
    reload_parser.add_argument('module', help='模块名称')

    args = parser.parse_args()

    updater = create_module_updater()

    if args.command == 'list':
        if args.module:
            info = updater.get_module_info(args.module)
            print(f"模块: {info.get('name')}")
            print(f"路径: {info.get('path')}")
            print(f"版本: {info.get('version', 'N/A')}")
            print(f"描述: {info.get('description', 'N/A')}")

            backups = updater.list_backups(args.module)
            if backups:
                print(f"\n备份列表:")
                for backup in backups:
                    print(f"  - {backup}")
        else:
            modules = updater.list_modules()
            print(f"找到 {len(modules)} 个模块:")
            for module in modules:
                print(f"  - {module.get('name')} (v{module.get('version', 'N/A')})")

    elif args.command == 'backup':
        if updater.backup_module(args.module):
            print(f"备份成功: {args.module}")
        else:
            print(f"备份失败: {args.module}")

    elif args.command == 'restore':
        if updater.restore_module(args.module, args.backup):
            print(f"恢复成功: {args.module}")
        else:
            print(f"恢复失败: {args.module}")

    elif args.command == 'update':
        if updater.update_module(args.module, args.source, not args.no_backup):
            print(f"更新成功: {args.module}")
            print("请重启应用以使更改生效")
        else:
            print(f"更新失败: {args.module}")

    elif args.command == 'reload':
        if updater.reload_module(args.module):
            print(f"重新加载成功: {args.module}")
            print("请重启应用以使更改生效")
        else:
            print(f"重新加载失败: {args.module}")


if __name__ == '__main__':
    main()
