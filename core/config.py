import logging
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
                # 自动生成连接池名称
                pool_name = f"pool_{host}_{port}_{database}_{hash(str(datetime.now()))}"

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
        sql = f"DELETE FROM {table} WHERE {where} LIMIT 1"
        return self.execute(sql, where_params)

    def select(self, table: str, fields: Union[str, List] = "*",
               where: str = None, where_params: Union[Tuple, List, Dict] = None,
               order_by: str = None, limit: int = None, offset: int = None) -> List[Dict]:
        """
        查询数据（ORM风格）

        Args:
            table: 表名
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

        if where:
            sql += f" WHERE {where}"

        if order_by:
            sql += f" ORDER BY {order_by}"

        if limit is not None:
            sql += f" LIMIT {limit}"
            if offset is not None:
                sql += f" OFFSET {offset}"

        return self.query(sql, where_params)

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

    @classmethod
    def close_all_pools(cls):
        """关闭所有连接池"""
        with cls._pools_lock:
            for pool_name in list(cls._pools.keys()):
                cls._pools[pool_name].close()
                del cls._pools[pool_name]
            logger.info("关闭所有连接池")
