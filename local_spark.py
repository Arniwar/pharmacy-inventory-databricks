import os, sys, tempfile
from pathlib import Path
from pyspark.sql import SparkSession
from pyspark import SparkContext
from delta.tables import DeltaTable

def start():
    if SparkContext._active_spark_context is not None or os.getenv("DATABRICKS_RUNTIME_VERSION"):
        raise RuntimeError("Usa un kernel local nuevo para esta práctica.")
    os.environ["PYSPARK_PYTHON"] = sys.executable
    os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"
    base = Path(__file__).resolve().parent / ".local"
    run = Path(tempfile.mkdtemp(dir=base, prefix="run-"))
    spark = (SparkSession.builder.master("local[2]").appName("FarmaXarxa")
        .config("spark.ui.enabled","false")
        .config("spark.ui.showConsoleProgress","false")
        .config("spark.driver.extraClassPath",str(base)+os.pathsep+str(base/"*"))
        .config("spark.delta.logStore.file.impl","io.delta.storage.LocalLogStore")
        .config("spark.hadoop.fs.file.impl","WindowsLocalFS")
        .config("spark.sql.warehouse.dir",run.as_uri())
        .config("spark.sql.catalogImplementation","in-memory")
        .config("spark.sql.extensions","io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog","org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.databricks.delta.schema.autoMerge.enabled","false")
        .config("spark.databricks.delta.snapshotPartitions","1")
        .config("spark.sql.shuffle.partitions","2")
        .getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    assert spark.sparkContext.master == "local[2]"
    assert spark.conf.get("spark.sql.warehouse.dir").endswith(run.name)
    return spark
