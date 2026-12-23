import os
from dotenv import load_dotenv, find_dotenv
from mapepire_python import DaemonServer, SQLJob, QueryOptions


class IBMiConnection:
    def __init__(self, mapepire_host=None, mapepire_user=None, mapepire_password=None, mapepire_port=None, mapepire_ignore_unauthorized=None):
        """
        Prepare a connection to IBM i via Mapepire.

        Every parameter that is not given is read from the environment
        (or a .env file).

        :param mapepire_host: host name of the Mapepire server (MAPEPIRE_HOST)
        :param mapepire_user: user profile for the sign-on (MAPEPIRE_USER)
        :param mapepire_password: password of the user (MAPEPIRE_PASSWORD)
        :param mapepire_port: port of the Mapepire server (MAPEPIRE_PORT, default 8076)
        :param mapepire_ignore_unauthorized: accept untrusted certificates (MAPEPIRE_IGNORE_UNAUTHORIZED)
        :raises ValueError: if host, user or password is missing
        """
        __find_env = find_dotenv(usecwd=True)
        load_dotenv(__find_env)
        self._job = None
        self.mapepire_host = mapepire_host or os.getenv("MAPEPIRE_HOST")
        self.mapepire_user = mapepire_user or os.getenv("MAPEPIRE_USER")
        self.mapepire_password = mapepire_password or os.getenv("MAPEPIRE_PASSWORD")
        self.mapepire_port = int(mapepire_port or os.getenv("MAPEPIRE_PORT") or 8076)
        if mapepire_ignore_unauthorized is None:
            self.mapepire_ignore_unauthorized = os.getenv("MAPEPIRE_IGNORE_UNAUTHORIZED", "false").lower() == "true"
        else:
            self.mapepire_ignore_unauthorized = mapepire_ignore_unauthorized
        self._check()
    def __enter__(self):
        """
        Open the SQL job when entering a ``with`` block.

        :return: this connection, ready for query()
        :raises Exception: if the connection to the server fails
        """
        server = DaemonServer(
            host=self.mapepire_host,
            port=self.mapepire_port,
            user=self.mapepire_user,
            password=self.mapepire_password,
        )
        server.ignoreUnauthorized = self.mapepire_ignore_unauthorized
        SQL_job = SQLJob()
        try:
            SQL_job.connect(server)
        except Exception:
            SQL_job.close()
            raise
        self._job = SQL_job
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Close the SQL job when leaving the ``with`` block.

        :param exc_type: type of the exception raised in the block, or None
        :param exc_val: the exception raised in the block, or None
        :param exc_tb: traceback of the exception, or None
        """
        try:
            self._job.close()
        finally:
            self._job = None  # passiert auch, wenn close() scheitert

    def _check(self):
        """
        Check that all required connection values are set.

        :raises ValueError: lists every missing value (host, user, password)
        """
        missing = []
        if self.mapepire_host in  (None, ''):
            missing.append("MAPEPIRE_HOST")
        if self.mapepire_user in (None, ''):
            missing.append("MAPEPIRE_USER")
        if self.mapepire_password in (None, ''):
            missing.append("MAPEPIRE_PASSWORD")
        if missing:
            raise ValueError(f"missing parameters: {', '.join(missing)}")


    def query(self, sql: str, parameters: list | None = None) -> list:
        """
        Execute query and return results

        Fetches all rows in blocks of 500.

        :param sql: SQL to execute
        :param parameters: list of parameters to pass to SQL (for the ``?`` markers)
        :return: all result rows, each row as dict (column name -> value)
        :raises RuntimeError: if called outside a ``with`` block (no open job)
        """
        if self._job is None:
            raise RuntimeError("No job for Mapepire found")

        with self._job.query(sql, QueryOptions(parameters=parameters)) as query:
            result = query.run(rows_to_fetch=500)
            rows = list(result.data)
            while not result.is_done:
                result = query.fetch_more(rows_to_fetch=500)
                rows.extend(result.data)
            return rows
