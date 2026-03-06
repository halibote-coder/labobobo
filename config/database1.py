import logging
import os
import threading
from contextlib import contextmanager
from datetime import datetime
from typing import Any, List, Dict, Optional, Tuple, Union

import pymysql
from dbutils.pooled_db import PooledDB
from pymysql.cursors import DictCursor

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def _get_db_config():
    """从环境变量获取数据库配置，支持生产环境和开发环境"""
    return {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', '3306')),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', 'root'),
        'database': os.getenv('DB_NAME', 'task_management'),
    }


class BaseMySql:
    """
    高级 MySQL 数据库操作类
    支持连接池、事务、ORM风格操作、批量操作等
    """

    # 类变量，存储所有连接池实例
    _pools = {}
    _pools_lock = threading.RLock()

    def __init__(
            self,
            host: str = 'localhost',
            port: int = 3306,
            user: str = 'root',
            password: str = 'root',
            database: str = 'task_management',
            charset: str = 'utf8mb4',
            pool_name: str = None,
            pool_size: int = 5,
            autocommit: bool = True,
            use_pool: bool = True,
            **kwargs
    ):
        """
        初始化MySQL连接

        Args:
            host: 主机地址
            port: 端口
            user: 用户名
            password: 密码
            database: 数据库名
            charset: 字符集
            pool_name: 连接池名称，不传则自动生成
            pool_size: 连接池大小
            autocommit: 是否自动提交
            use_pool: 是否使用连接池
            **kwargs: 其他pymysql连接参数
        """
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.charset = charset
        self.autocommit = autocommit
        self.use_pool = use_pool
        self.kwargs = kwargs

        # 连接池相关
        if use_pool:
            if pool_name is None:
                # 基于数据库配置生成固定的连接池名称，确保相同配置共享连接池
                pool_name = f"pool_{host}_{port}_{database}"

            self.pool_name = pool_name

            # 确保同一个配置只创建一个连接池
            with self._pools_lock:
                if pool_name not in self._pools:
                    logger.info(f"创建MySQL连接池: {pool_name}, 大小: {pool_size}")
                    self._pools[pool_name] = PooledDB(
                        creator=pymysql,
                        maxconnections=pool_size,
                        mincached=2,
                        maxcached=pool_size,
                        blocking=True,
                        host=host,
                        port=port,
                        user=user,
                        password=password,
                        database=database,
                        charset=charset,
                        autocommit=autocommit,
                        cursorclass=DictCursor,
                        **kwargs
                    )

        self._connection = None
        self._cursor = None
        self._in_transaction = False
        self._last_sql = None

    def get_connection(self):
        """获取数据库连接"""
        if self.use_pool:
            if self.pool_name not in self._pools:
                raise ValueError(f"连接池 '{self.pool_name}' 不存在")
            return self._pools[self.pool_name].connection()
        else:
            if self._connection is None or not self._connection.open:
                self._connection = pymysql.connect(
                    host=self.host,
                    port=self.port,
                    user=self.user,
                    password=self.password,
                    database=self.database,
                    charset=self.charset,
                    autocommit=self.autocommit,
                    cursorclass=DictCursor,
                    **self.kwargs
                )
            return self._connection

    @contextmanager
    def get_cursor(self, cursor_type: Any = DictCursor):
        """
        获取游标的上下文管理器

        Args:
            cursor_type: 游标类型，默认为字典游标

        Yields:
            数据库游标
        """
        connection = self.get_connection()
        cursor = None
        try:
            cursor = connection.cursor(cursor_type)
            yield cursor
        except Exception as e:
            connection.rollback()
            logger.error(f"数据库操作失败: {e}, SQL: {self._last_sql}")
            raise
        finally:
            if cursor is not None:
                cursor.close()
            # 如果不是使用连接池，也不是在事务中，则关闭连接
            if not self.use_pool and not self._in_transaction and self._connection:
                self._connection.close()
                self._connection = None

    def execute(self, sql: str, params: Union[Tuple, List, Dict] = None) -> int:
        """
        执行SQL语句（INSERT, UPDATE, DELETE）

        Args:
            sql: SQL语句
            params: 参数

        Returns:
            影响的行数
        """
        self._last_sql = sql
        with self.get_cursor() as cursor:
            try:
                affected_rows = cursor.execute(sql, params)
                if not self._in_transaction and self.autocommit:
                    cursor.connection.commit()
                logger.debug(f"执行SQL: {sql}, 参数: {params}, 影响行数: {affected_rows}")
                return affected_rows
            except Exception as e:
                logger.error(f"执行SQL失败: {e}, SQL: {sql}")
                raise

    def executemany(self, sql: str, params_list: List[Union[Tuple, List, Dict]]) -> int:
        """
        批量执行SQL语句

        Args:
            sql: SQL语句
            params_list: 参数列表

        Returns:
            影响的行数
        """
        self._last_sql = sql
        with self.get_cursor() as cursor:
            try:
                affected_rows = cursor.executemany(sql, params_list)
                if not self._in_transaction and self.autocommit:
                    cursor.connection.commit()
                logger.debug(f"批量执行SQL: {sql}, 参数数量: {len(params_list)}, 影响行数: {affected_rows}")
                return affected_rows
            except Exception as e:
                logger.error(f"批量执行SQL失败: {e}, SQL: {sql}")
                raise

    def query(self, sql: str, params: Union[Tuple, List, Dict] = None) -> List[Dict]:
        """
        查询数据

        Args:
            sql: SQL查询语句
            params: 参数

        Returns:
            查询结果列表
        """
        self._last_sql = sql
        with self.get_cursor() as cursor:
            try:
                cursor.execute(sql, params)
                result = cursor.fetchall()
                logger.debug(f"查询SQL: {sql}, 参数: {params}, 结果数量: {len(result)}")
                return result
            except Exception as e:
                logger.error(f"查询失败: {e}, SQL: {sql}")
                raise

    def query_one(self, sql: str, params: Union[Tuple, List, Dict] = None) -> Optional[Dict]:
        """
        查询单条数据

        Args:
            sql: SQL查询语句
            params: 参数

        Returns:
            单条查询结果，无结果时返回None
        """
        self._last_sql = sql
        with self.get_cursor() as cursor:
            try:
                cursor.execute(sql, params)
                result = cursor.fetchone()
                logger.debug(f"查询单条SQL: {sql}, 参数: {params}, 结果: {result is not None}")
                return result
            except Exception as e:
                logger.error(f"查询单条失败: {e}, SQL: {sql}")
                raise

    def query_value(self, sql: str, params: Union[Tuple, List, Dict] = None, default: Any = None) -> Any:
        """
        查询单个值

        Args:
            sql: SQL查询语句
            params: 参数
            default: 默认值

        Returns:
            查询的单个值
        """
        result = self.query_one(sql, params)
        if result is not None:
            return list(result.values())[0] if result else default
        return default

    def insert(self, table: str, data: Dict, ignore_duplicate: bool = False) -> int:
        """
        插入单条数据

        Args:
            table: 表名
            data: 数据字典
            ignore_duplicate: 是否忽略重复键错误

        Returns:
            插入的行ID
        """
        if not data:
            raise ValueError("插入数据不能为空")

        keys = ', '.join(data.keys())
        values_placeholder = ', '.join(['%s'] * len(data))
        ignore = 'IGNORE ' if ignore_duplicate else ''

        sql = f"INSERT {ignore}INTO {table} ({keys}) VALUES ({values_placeholder})"
        params = tuple(data.values())

        with self.get_cursor() as cursor:
            try:
                cursor.execute(sql, params)
                if not self._in_transaction and self.autocommit:
                    cursor.connection.commit()
                last_id = cursor.lastrowid
                logger.debug(f"插入数据到 {table}, 数据: {data}, 最后ID: {last_id}")
                return last_id
            except Exception as e:
                logger.error(f"插入数据失败: {e}, 表: {table}, 数据: {data}")
                raise

    def insert_many(self, table: str, data_list: List[Dict], ignore_duplicate: bool = False) -> int:
        """
        批量插入数据

        Args:
            table: 表名
            data_list: 数据字典列表
            ignore_duplicate: 是否忽略重复键错误

        Returns:
            影响的行数
        """
        if not data_list:
            raise ValueError("插入数据列表不能为空")

        # 确保所有字典有相同的键
        keys = data_list[0].keys()
        for data in data_list[1:]:
            if data.keys() != keys:
                raise ValueError("批量插入的所有字典必须具有相同的键")

        keys_str = ', '.join(keys)
        values_placeholder = ', '.join(['%s'] * len(keys))
        ignore = 'IGNORE ' if ignore_duplicate else ''

        sql = f"INSERT {ignore}INTO {table} ({keys_str}) VALUES ({values_placeholder})"
        params = [tuple(data[key] for key in keys) for data in data_list]

        return self.executemany(sql, params)

    def update(self, table: str, data: Dict, where: str, where_params: Union[Tuple, List, Dict] = None) -> int:
        """
        更新数据

        Args:
            table: 表名
            data: 要更新的数据字典
            where: WHERE条件
            where_params: WHERE条件参数

        Returns:
            影响的行数
        """
        if not data:
            raise ValueError("更新数据不能为空")

        set_clause = ', '.join([f"{key}=%s" for key in data.keys()])
        sql = f"UPDATE {table} SET {set_clause} WHERE {where}"

        # 合并参数
        params = tuple(data.values())
        if where_params:
            if isinstance(where_params, dict):
                params += tuple(where_params.values())
            else:
                params += tuple(where_params)

        return self.execute(sql, params)

    def delete(self, table: str, where: str, where_params: Union[Tuple, List, Dict] = None) -> int:
        """
        删除数据

        Args:
            table: 表名
            where: WHERE条件
            params: 参数

        Returns:
            影响的行数
        """
        sql = f"DELETE FROM {table} WHERE {where}"
        return self.execute(sql, where_params)

    def delete_one(self, table: str, where: str, where_params: Union[Tuple, List, Dict] = None) -> int:
        """
        删除数据

        Args:
            table: 表名
            where: WHERE条件
            params: 参数

        Returns:
            影响的行数
        """
        sql = f"DELETE FROM {table} WHERE {where}"
        return self.execute(sql, where_params)

    def select(self, table: str, fields: Union[str, List] = "*",
               where: str = None, where_params: Union[Tuple, List, Dict] = None,
               order_by: str = None, limit: int = None, offset: int = None,
               group_by: str = None, having: str = None, having_params: Union[Tuple, List, Dict] = None) -> List[Dict]:
        """
        查询数据（ORM风格）

        Args:
            table: 表名
            fields: 字段列表或字符串，支持CASE WHEN表达式
            where: WHERE条件
            where_params: WHERE条件参数
            order_by: 排序
            limit: 限制数量
            offset: 偏移量
            group_by: GROUP BY子句
            having: HAVING子句
            having_params: HAVING条件参数

        Returns:
            查询结果列表
        """
        if isinstance(fields, list):
            fields = ', '.join(fields)

        sql = f"SELECT {fields} FROM {table}"

        if where:
            sql += f" WHERE {where}"

        if group_by:
            sql += f" GROUP BY {group_by}"

        if having:
            sql += f" HAVING {having}"

        if order_by:
            sql += f" ORDER BY {order_by}"

        if limit is not None:
            sql += f" LIMIT {limit}"
            if offset is not None:
                sql += f" OFFSET {offset}"

        params = where_params
        if having_params:
            if params:
                if isinstance(params, tuple):
                    params = list(params)
                if isinstance(having_params, tuple):
                    params = params + list(having_params)
                elif isinstance(having_params, list):
                    params = params + having_params
                elif isinstance(having_params, dict):
                    params = params + list(having_params.values())
            else:
                params = having_params

        return self.query(sql, tuple(params) if params else None)

    def select_one(self, table: str, fields: Union[str, List] = "*",
                   where: str = None, where_params: Union[Tuple, List, Dict] = None,
                   order_by: str = None) -> Optional[Dict]:
        """
        查询单条数据（ORM风格）

        Args:
            table: 表名
            fields: 字段列表或字符串
            where: WHERE条件
            where_params: WHERE条件参数
            order_by: 排序

        Returns:
            单条查询结果
        """
        results = self.select(table, fields, where, where_params, order_by, limit=1)
        return results[0] if results else None

    def count(self, table: str, where: str = None, where_params: Union[Tuple, List, Dict] = None) -> int:
        """
        统计数量

        Args:
            table: 表名
            where: WHERE条件
            where_params: WHERE条件参数

        Returns:
            数量
        """
        sql = f"SELECT COUNT(*) as count FROM {table}"
        if where:
            sql += f" WHERE {where}"

        result = self.query_one(sql, where_params)
        return result['count'] if result else 0

    def exists(self, table: str, where: str, where_params: Union[Tuple, List, Dict] = None) -> bool:
        """
        检查记录是否存在

        Args:
            table: 表名
            where: WHERE条件
            where_params: WHERE条件参数

        Returns:
            是否存在
        """
        sql = f"SELECT 1 FROM {table} WHERE {where} LIMIT 1"
        result = self.query_one(sql, where_params)
        return result is not None

    @contextmanager
    def transaction(self):
        """
        事务上下文管理器

        Yields:
            当前数据库实例
        """
        connection = self.get_connection()
        self._in_transaction = True

        try:
            # 开始事务
            original_autocommit = connection.get_autocommit()
            connection.autocommit(False)

            yield self

            # 提交事务
            connection.commit()
            logger.debug("事务提交成功")

        except Exception as e:
            # 回滚事务
            connection.rollback()
            logger.error(f"事务执行失败，已回滚: {e}")
            raise

        finally:
            # 恢复原始autocommit设置
            connection.autocommit(original_autocommit)
            self._in_transaction = False

            # 如果不是使用连接池，则关闭连接
            if not self.use_pool and self._connection:
                self._connection.close()
                self._connection = None

    def begin(self):
        """开始事务"""
        if self._in_transaction:
            raise RuntimeError("已经在一个事务中")

        self._connection = self.get_connection()
        self._connection.autocommit(False)
        self._in_transaction = True
        logger.debug("开始事务")

    def commit(self):
        """提交事务"""
        if not self._in_transaction:
            raise RuntimeError("没有活动的事务")

        try:
            self._connection.commit()
            logger.debug("提交事务")
        finally:
            self._connection.autocommit(True)
            self._in_transaction = False

            # 如果不是使用连接池，则关闭连接
            if not self.use_pool and self._connection:
                self._connection.close()
                self._connection = None

    def rollback(self):
        """回滚事务"""
        if not self._in_transaction:
            raise RuntimeError("没有活动的事务")

        try:
            self._connection.rollback()
            logger.debug("回滚事务")
        finally:
            self._connection.autocommit(True)
            self._in_transaction = False

            # 如果不是使用连接池，则关闭连接
            if not self.use_pool and self._connection:
                self._connection.close()
                self._connection = None

    def table_exists(self, table_name: str) -> bool:
        """
        检查表是否存在

        Args:
            table_name: 表名

        Returns:
            表是否存在
        """
        sql = """
              SELECT COUNT(*) as count
              FROM information_schema.tables
              WHERE table_schema = DATABASE() AND table_name = %s \
              """
        result = self.query_one(sql, (table_name,))
        return result['count'] > 0 if result else False

    def create_table(self, table_name: str, columns: Dict, primary_key: str = None,
                     engine: str = 'InnoDB', charset: str = 'utf8mb4', if_not_exists: bool = True):
        """
        创建表

        Args:
            table_name: 表名
            columns: 列定义字典，格式：{'column_name': 'definition'}
            primary_key: 主键
            engine: 存储引擎
            charset: 字符集
            if_not_exists: 是否使用IF NOT EXISTS
        """
        if_not_exists_sql = "IF NOT EXISTS " if if_not_exists else ""

        columns_sql = []
        for column_name, definition in columns.items():
            columns_sql.append(f"  {column_name} {definition}")

        create_sql = f"CREATE TABLE {if_not_exists_sql}{table_name} (\n"
        create_sql += ",\n".join(columns_sql)

        if primary_key:
            create_sql += f",\n  PRIMARY KEY ({primary_key})"

        create_sql += f"\n) ENGINE={engine} DEFAULT CHARSET={charset};"

        return self.execute(create_sql)

    def drop_table(self, table_name: str, if_exists: bool = True):
        """
        删除表

        Args:
            table_name: 表名
            if_exists: 是否使用IF EXISTS
        """
        if_exists_sql = "IF EXISTS " if if_exists else ""
        sql = f"DROP TABLE {if_exists_sql}{table_name}"
        return self.execute(sql)

    def get_last_sql(self) -> str:
        """
        获取最后执行的SQL语句

        Returns:
            最后执行的SQL语句
        """
        return self._last_sql

    def ping(self, reconnect: bool = True) -> bool:
        """
        检查连接是否可用

        Args:
            reconnect: 是否尝试重连

        Returns:
            连接是否正常
        """
        try:
            with self.get_cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                return result is not None
        except Exception as e:
            logger.error(f"数据库连接检查失败: {e}")
            if reconnect:
                logger.info("尝试重新连接数据库")
                try:
                    self.reconnect()
                    return True
                except:
                    return False
            return False

    def reconnect(self):
        """重新连接数据库"""
        if self.use_pool:
            # 对于连接池，关闭并重新创建连接池
            with self._pools_lock:
                if self.pool_name in self._pools:
                    self._pools[self.pool_name].close()
                    del self._pools[self.pool_name]

            # 使用 DBUtils 重新创建连接池
            self._pools[self.pool_name] = PooledDB(
                creator=pymysql,
                maxconnections=5,
                mincached=2,
                maxcached=5,
                blocking=True,
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset=self.charset,
                autocommit=self.autocommit,
                cursorclass=DictCursor,
                **self.kwargs
            )
        else:
            # 关闭现有连接
            if self._connection and self._connection.open:
                self._connection.close()
            self._connection = None

    def close(self):
        """关闭所有连接"""
        if self.use_pool:
            with self._pools_lock:
                if self.pool_name in self._pools:
                    self._pools[self.pool_name].close()
                    del self._pools[self.pool_name]
                    logger.info(f"关闭连接池: {self.pool_name}")
        else:
            if self._connection and self._connection.open:
                self._connection.close()
                self._connection = None
                logger.info("关闭数据库连接")

    def __enter__(self):
        """上下文管理器入口"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.close()

    def increment(self, table: str, field: str, where: str = None, where_params: Union[Tuple, List, Dict] = None, step: int = 1) -> int:
        """
        字段值递增

        Args:
            table: 表名
            field: 字段名
            where: WHERE条件
            where_params: WHERE条件参数
            step: 递增步长，默认为1

        Returns:
            影响的行数
        """
        sql = f"UPDATE {table} SET {field} = {field} + {step}"
        if where:
            sql += f" WHERE {where}"
        return self.execute(sql, where_params)

    def decrement(self, table: str, field: str, where: str = None, where_params: Union[Tuple, List, Dict] = None, step: int = 1) -> int:
        """
        字段值递减

        Args:
            table: 表名
            field: 字段名
            where: WHERE条件
            where_params: WHERE条件参数
            step: 递减步长，默认为1

        Returns:
            影响的行数
        """
        return self.increment(table, field, where, where_params, -step)

    def select_join(self, table: str, joins: List[Dict], fields: Union[str, List] = "*",
                    where: str = None, where_params: Union[Tuple, List, Dict] = None,
                    order_by: str = None, limit: int = None, offset: int = None) -> List[Dict]:
        """
        简化的JOIN查询

        Args:
            table: 主表名
            joins: JOIN条件列表，格式：[{'table': 'users', 'on': 'mood.user_id = users.id', 'type': 'LEFT'}]
            fields: 字段列表或字符串
            where: WHERE条件
            where_params: WHERE条件参数
            order_by: 排序
            limit: 限制数量
            offset: 偏移量

        Returns:
            查询结果列表
        """
        if isinstance(fields, list):
            fields = ', '.join(fields)

        sql = f"SELECT {fields} FROM {table}"

        for join in joins:
            join_type = join.get('type', 'LEFT')
            join_table = join['table']
            join_on = join['on']
            sql += f" {join_type} JOIN {join_table} ON {join_on}"

        if where:
            sql += f" WHERE {where}"

        if order_by:
            sql += f" ORDER BY {order_by}"

        if limit is not None:
            sql += f" LIMIT {limit}"
            if offset is not None:
                sql += f" OFFSET {offset}"

        return self.query(sql, where_params)

    def select_join_one(self, table: str, joins: List[Dict], fields: Union[str, List] = "*",
                        where: str = None, where_params: Union[Tuple, List, Dict] = None,
                        order_by: str = None) -> Optional[Dict]:
        """
        简化的JOIN查询单条记录

        Args:
            table: 主表名
            joins: JOIN条件列表
            fields: 字段列表或字符串
            where: WHERE条件
            where_params: WHERE条件参数
            order_by: 排序

        Returns:
            单条查询结果
        """
        results = self.select_join(table, joins, fields, where, where_params, order_by, limit=1)
        return results[0] if results else None

    def select_by_ids(self, table: str, id_field: str, ids: List[int], fields: Union[str, List] = "*",
                      order_by: str = None) -> List[Dict]:
        """
        根据ID列表查询

        Args:
            table: 表名
            id_field: ID字段名
            ids: ID列表
            fields: 字段列表或字符串
            order_by: 排序

        Returns:
            查询结果列表
        """
        if not ids:
            return []

        placeholders = ', '.join(['%s'] * len(ids))
        where = f"{id_field} IN ({placeholders})"
        return self.select(table, fields, where, tuple(ids), order_by)

    def batch_update(self, table: str, data_list: List[Dict], id_field: str = 'id') -> int:
        """
        批量更新数据

        Args:
            table: 表名
            data_list: 数据字典列表，每个字典必须包含id_field字段
            id_field: ID字段名

        Returns:
            影响的行数
        """
        if not data_list:
            return 0

        affected_rows = 0
        for data in data_list:
            if id_field not in data:
                continue

            record_id = data[id_field]
            update_data = {k: v for k, v in data.items() if k != id_field}

            if update_data:
                affected_rows += self.update(table, update_data, f"{id_field} = %s", (record_id,))

        return affected_rows

    def get_or_create(self, table: str, data: Dict, unique_fields: List[str] = None) -> Tuple[Dict, bool]:
        """
        获取或创建记录

        Args:
            table: 表名
            data: 数据字典
            unique_fields: 唯一字段列表，用于判断记录是否存在

        Returns:
            (记录字典, 是否新创建)
        """
        if unique_fields:
            where_conditions = []
            where_params = []
            for field in unique_fields:
                if field in data:
                    where_conditions.append(f"{field} = %s")
                    where_params.append(data[field])

            if where_conditions:
                where = ' AND '.join(where_conditions)
                existing = self.select_one(table, where=where, where_params=tuple(where_params))
                if existing:
                    return existing, False

        new_id = self.insert(table, data)
        record = self.select_one(table, where='id = %s', where_params=(new_id,))
        return record, True

    def update_or_create(self, table: str, data: Dict, unique_fields: List[str] = None) -> Tuple[Dict, bool]:
        """
        更新或创建记录

        Args:
            table: 表名
            data: 数据字典
            unique_fields: 唯一字段列表，用于判断记录是否存在

        Returns:
            (记录字典, 是否新创建)
        """
        if unique_fields:
            where_conditions = []
            where_params = []
            for field in unique_fields:
                if field in data:
                    where_conditions.append(f"{field} = %s")
                    where_params.append(data[field])

            if where_conditions:
                where = ' AND '.join(where_conditions)
                existing = self.select_one(table, where=where, where_params=tuple(where_params))
                if existing:
                    update_data = {k: v for k, v in data.items() if k not in unique_fields}
                    if update_data:
                        self.update(table, update_data, where=where, where_params=tuple(where_params))
                        updated = self.select_one(table, where=where, where_params=tuple(where_params))
                        return updated, False
                    return existing, False

        new_id = self.insert(table, data)
        record = self.select_one(table, where='id = %s', where_params=(new_id,))
        return record, True

    def select_with_exists(self, table: str, fields: Union[str, List] = "*",
                           exists_conditions: List[Dict] = None,
                           where: str = None, where_params: Union[Tuple, List, Dict] = None,
                           order_by: str = None, limit: int = None, offset: int = None) -> List[Dict]:
        """
        带EXISTS子查询的SELECT

        Args:
            table: 表名
            fields: 字段列表或字符串
            exists_conditions: EXISTS条件列表，格式：[{'table': 'mood_likes', 'where': 'mood_id = mood.id AND user_id = %s', 'params': (user_id,), 'alias': 'is_liked'}]
            where: WHERE条件
            where_params: WHERE条件参数
            order_by: 排序
            limit: 限制数量
            offset: 偏移量

        Returns:
            查询结果列表
        """
        if isinstance(fields, list):
            fields = ', '.join(fields)

        sql = f"SELECT {fields} FROM {table}"

        if exists_conditions:
            for exists_cond in exists_conditions:
                exists_table = exists_cond['table']
                exists_where = exists_cond['where']
                exists_alias = exists_cond.get('alias', '')
                alias_part = f" AS {exists_alias}" if exists_alias else ''
                sql += f", EXISTS(SELECT 1 FROM {exists_table} WHERE {exists_where}){alias_part}"

        if where:
            sql += f" WHERE {where}"

        if order_by:
            sql += f" ORDER BY {order_by}"

        if limit is not None:
            sql += f" LIMIT {limit}"
            if offset is not None:
                sql += f" OFFSET {offset}"

        params = where_params if where_params else ()
        if exists_conditions:
            for exists_cond in exists_conditions:
                exists_params = exists_cond.get('params', ())
                if exists_params:
                    if isinstance(params, tuple):
                        params = params + tuple(exists_params)
                    elif isinstance(params, list):
                        params = params + list(exists_params)

        return self.query(sql, params)

    def select_with_subquery(self, table: str, fields: Union[str, List] = "*",
                            subqueries: List[Dict] = None,
                            where: str = None, where_params: Union[Tuple, List, Dict] = None,
                            order_by: str = None, limit: int = None, offset: int = None) -> List[Dict]:
        """
        带子查询的SELECT

        Args:
            table: 表名
            fields: 字段列表或字符串
            subqueries: 子查询列表，格式：[{'query': 'SELECT COUNT(*) FROM comments WHERE mood_id = mood.id', 'alias': 'comments_count'}]
            where: WHERE条件
            where_params: WHERE条件参数
            order_by: 排序
            limit: 限制数量
            offset: 偏移量

        Returns:
            查询结果列表
        """
        if isinstance(fields, list):
            fields = ', '.join(fields)

        sql = f"SELECT {fields} FROM {table}"

        if subqueries:
            for subquery in subqueries:
                subquery_sql = subquery['query']
                subquery_alias = subquery['alias']
                sql += f", ({subquery_sql}) AS {subquery_alias}"

        if where:
            sql += f" WHERE {where}"

        if order_by:
            sql += f" ORDER BY {order_by}"

        if limit is not None:
            sql += f" LIMIT {limit}"
            if offset is not None:
                sql += f" OFFSET {offset}"

        return self.query(sql, where_params)

    def count_join(self, table: str, joins: List[Dict] = None, where: str = None, where_params: Union[Tuple, List, Dict] = None) -> int:
        """
        统计数量（支持JOIN）

        Args:
            table: 表名
            joins: JOIN条件列表
            where: WHERE条件
            where_params: WHERE条件参数

        Returns:
            数量
        """
        sql = f"SELECT COUNT(*) as count FROM {table}"

        if joins:
            for join in joins:
                join_type = join.get('type', 'LEFT')
                join_table = join['table']
                join_on = join['on']
                sql += f" {join_type} JOIN {join_table} ON {join_on}"

        if where:
            sql += f" WHERE {where}"

        result = self.query_one(sql, where_params)
        return result['count'] if result else 0

    def find_by(self, table: str, field: str, value: Any, fields: Union[str, List] = "*") -> Optional[Dict]:
        """
        根据单个字段查找记录

        Args:
            table: 表名
            field: 字段名
            value: 字段值
            fields: 要查询的字段

        Returns:
            查询结果
        """
        return self.select_one(table, fields, where=f"{field} = %s", where_params=(value,))

    def find_many_by(self, table: str, field: str, value: Any, fields: Union[str, List] = "*", order_by: str = None, limit: int = None) -> List[Dict]:
        """
        根据单个字段查找多条记录

        Args:
            table: 表名
            field: 字段名
            value: 字段值
            fields: 要查询的字段
            order_by: 排序
            limit: 限制数量

        Returns:
            查询结果列表
        """
        return self.select(table, fields, where=f"{field} = %s", where_params=(value,), order_by=order_by, limit=limit)

    def bulk_delete(self, table: str, id_field: str, ids: List[int]) -> int:
        """
        批量删除

        Args:
            table: 表名
            id_field: ID字段名
            ids: ID列表

        Returns:
            影响的行数
        """
        if not ids:
            return 0

        placeholders = ', '.join(['%s'] * len(ids))
        where = f"{id_field} IN ({placeholders})"
        return self.delete(table, where, tuple(ids))

    def upsert(self, table: str, data: Dict, unique_fields: List[str] = None, update_fields: List[str] = None) -> int:
        """
        插入或更新（MySQL的ON DUPLICATE KEY UPDATE）

        Args:
            table: 表名
            data: 数据字典
            unique_fields: 唯一字段列表（用于ON DUPLICATE KEY UPDATE）
            update_fields: 更新字段列表（为空则更新所有非唯一字段）

        Returns:
            插入或更新的记录ID
        """
        if not data:
            raise ValueError("插入数据不能为空")

        keys = ', '.join(data.keys())
        values_placeholder = ', '.join(['%s'] * len(data))
        params = tuple(data.values())

        sql = f"INSERT INTO {table} ({keys}) VALUES ({values_placeholder})"

        if unique_fields:
            if update_fields is None:
                update_fields = [k for k in data.keys() if k not in unique_fields]

            if update_fields:
                update_clause = ', '.join([f"{field} = VALUES({field})" for field in update_fields])
                sql += f" ON DUPLICATE KEY UPDATE {update_clause}"

        with self.get_cursor() as cursor:
            try:
                cursor.execute(sql, params)
                if not self._in_transaction and self.autocommit:
                    cursor.connection.commit()
                last_id = cursor.lastrowid
                logger.debug(f"插入或更新数据到 {table}, 数据: {data}, 最后ID: {last_id}")
                return last_id
            except Exception as e:
                logger.error(f"插入或更新数据失败: {e}, 表: {table}, 数据: {data}")
                raise

    @classmethod
    def close_all_pools(cls):
        """关闭所有连接池"""
        with cls._pools_lock:
            for pool_name in list(cls._pools.keys()):
                cls._pools[pool_name].close()
                del cls._pools[pool_name]
            logger.info("关闭所有连接池")

    def aggregate(self, table: str, group_by: Union[str, List], aggregations: Dict,
                where: str = None, where_params: Union[Tuple, List, Dict] = None,
                having: str = None, having_params: Union[Tuple, List, Dict] = None,
                order_by: str = None, limit: int = None) -> List[Dict]:
        """
        聚合查询（GROUP BY + 聚合函数）

        Args:
            table: 表名
            group_by: 分组字段，可以是字符串或列表
            aggregations: 聚合函数字典，格式：{'alias': 'FUNCTION(field)'}
                       例如：{'total': 'COUNT(*)', 'avg_price': 'AVG(price)', 'max_date': 'MAX(created_at)'}
            where: WHERE条件
            where_params: WHERE条件参数
            having: HAVING子句
            having_params: HAVING条件参数
            order_by: 排序
            limit: 限制数量

        Returns:
            聚合查询结果列表

        Examples:
            db.aggregate('orders', 'user_id', {'total': 'COUNT(*)', 'amount': 'SUM(amount)'})

            db.aggregate('sales', ['region', 'category'], 
                       {'total_sales': 'SUM(amount)', 'avg_price': 'AVG(price)'},
                       where='date >= %s', where_params=('2024-01-01',),
                       having='total_sales > %s', having_params=(1000,))
        """
        if isinstance(group_by, list):
            group_by_str = ', '.join(group_by)
        else:
            group_by_str = group_by

        agg_fields = []
        for alias, func in aggregations.items():
            agg_fields.append(f"{func} as {alias}")

        fields = ', '.join(agg_fields)
        if isinstance(group_by, list):
            fields = f"{fields}, {', '.join(group_by)}"
        else:
            fields = f"{fields}, {group_by_str}"

        sql = f"SELECT {fields} FROM {table}"

        if where:
            sql += f" WHERE {where}"

        sql += f" GROUP BY {group_by_str}"

        if having:
            sql += f" HAVING {having}"

        if order_by:
            sql += f" ORDER BY {order_by}"

        if limit is not None:
            sql += f" LIMIT {limit}"

        params = where_params
        if having_params:
            if params:
                if isinstance(params, tuple):
                    params = list(params)
                if isinstance(having_params, tuple):
                    params = params + list(having_params)
                elif isinstance(having_params, list):
                    params = params + having_params
                elif isinstance(having_params, dict):
                    params = params + list(having_params.values())
            else:
                params = having_params

        return self.query(sql, tuple(params) if params else None)

    def union(self, queries: List[Dict], union_all: bool = False,
              order_by: str = None, limit: int = None, offset: int = None) -> List[Dict]:
        """
        UNION查询

        Args:
            queries: 查询字典列表，每个字典包含：
                     - 'table': 表名
                     - 'fields': 字段列表或字符串（可选，默认*）
                     - 'where': WHERE条件（可选）
                     - 'where_params': WHERE条件参数（可选）
            union_all: 是否使用UNION ALL（默认UNION）
            order_by: 排序
            limit: 限制数量
            offset: 偏移量

        Returns:
            UNION查询结果列表

        Examples:
            db.union([
                {'table': 'orders', 'where': 'status = %s', 'where_params': ('completed',)},
                {'table': 'refunds', 'where': 'status = %s', 'where_params': ('approved',)}
            ])

            db.union([
                {'table': 'users', 'fields': 'id, username', 'where': 'role = %s', 'where_params': ('admin',)},
                {'table': 'admins', 'fields': 'id, username'}
            ], union_all=True, limit=10)
        """
        select_queries = []
        all_params = []

        for query_info in queries:
            table = query_info['table']
            fields = query_info.get('fields', '*')
            where = query_info.get('where')
            where_params = query_info.get('where_params')

            if isinstance(fields, list):
                fields = ', '.join(fields)

            sql = f"SELECT {fields} FROM {table}"

            if where:
                sql += f" WHERE {where}"

            select_queries.append(sql)

            if where_params:
                if isinstance(where_params, dict):
                    all_params.extend(where_params.values())
                elif isinstance(where_params, (list, tuple)):
                    all_params.extend(where_params)

        union_type = 'UNION ALL' if union_all else 'UNION'
        sql = f' {union_type} '.join(select_queries)

        if order_by:
            sql += f" ORDER BY {order_by}"

        if limit is not None:
            sql += f" LIMIT {limit}"
            if offset is not None:
                sql += f" OFFSET {offset}"

        return self.query(sql, tuple(all_params) if all_params else None)

    def select_with_window(self, table: str, fields: Union[str, List],
                         window_functions: Dict,
                         where: str = None, where_params: Union[Tuple, List, Dict] = None,
                         order_by: str = None, limit: int = None, offset: int = None) -> List[Dict]:
        """
        带窗口函数的查询

        Args:
            table: 表名
            fields: 字段列表或字符串
            window_functions: 窗口函数字典，格式：{'alias': 'FUNCTION(...) OVER (PARTITION BY ... ORDER BY ...)'}
                           例如：{'row_num': 'ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at)'}
            where: WHERE条件
            where_params: WHERE条件参数
            order_by: 排序
            limit: 限制数量
            offset: 偏移量

        Returns:
            带窗口函数的查询结果列表

        Examples:
            db.select_with_window('sales', ['id', 'user_id', 'amount', 'date'],
                                {'row_num': 'ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY date DESC)',
                                 'rank': 'RANK() OVER (PARTITION BY user_id ORDER BY amount DESC)'})

            db.select_with_window('orders', ['id', 'user_id', 'total'],
                                {'running_total': 'SUM(total) OVER (PARTITION BY user_id ORDER BY created_at)'},
                                where='created_at >= %s', where_params=('2024-01-01',))
        """
        if isinstance(fields, list):
            fields_str = ', '.join(fields)
        else:
            fields_str = fields

        window_fields = []
        for alias, func in window_functions.items():
            window_fields.append(f"{func} as {alias}")

        all_fields = fields_str
        if window_fields:
            all_fields = f"{fields_str}, {', '.join(window_fields)}"

        sql = f"SELECT {all_fields} FROM {table}"

        if where:
            sql += f" WHERE {where}"

        if order_by:
            sql += f" ORDER BY {order_by}"

        if limit is not None:
            sql += f" LIMIT {limit}"
            if offset is not None:
                sql += f" OFFSET {offset}"

        return self.query(sql, where_params)
