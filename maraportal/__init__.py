# Enable PyMySQL as MySQLdb so Django can talk to MySQL without mysqlclient
try:
    import pymysql
    pymysql.install_as_MySQLdb()
except Exception:
    # If PyMySQL isn't installed yet, Django will error at runtime;
    # we'll install it in the environment.
    pass
