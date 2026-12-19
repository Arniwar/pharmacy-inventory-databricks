# FarmaXarxa | Pharmacy inventory

**What happens if the same seven sales run twice?** Two sales in Barcelona take paracetamol stock from 120 units to 90. Replaying the same batch left all 90 on the shelf.

[Open the notebook](FarmaXarxa.ipynb) · [Run in VS Code](#vs-code-on-windows) · [Run in Databricks](#databricks) · [Verify the result](#verify-the-result)

| Inventory | Before sales | After sales | Same batch again |
|---|---:|---:|---:|
| Paracetamol in Barcelona | 120 | 90 | **90** |
| All four cities | 725 | 605 | **605** |

This PySpark and Delta Lake notebook revisits my Databricks assignment for *Big Data aplicat* (EAC2). The original exercise covers Spark SQL, ranking, schema evolution, MERGE and Time Travel. I added data checks, a retry experiment and a comparison by product and city. The explanations are in Spanish, with Catalan column names and comments.

## The retry in Databricks Free Edition

The first run applied 120 units of sales across six product–city pairs. The retry skipped the write. Both attempts returned the same nine rows at **Delta version 7**. The notebook checks every row, so a change in one city cannot hide behind an offsetting change in another.

![Databricks retry check showing identical rows, version 7 and Barcelona stock of 120, 90 and 90](docs/databricks-idempotency.png)

The next step changed costs in Barcelona. That update took the table to **version 8** while the inventory stayed at **605 units**. Version numbers can vary between runs. The key check is that the retry leaves the version unchanged.

![Databricks final inventory and stage totals from 565 opening units to 605 closing units](docs/databricks-inventory.png)

### What changed in each MERGE?

The Delta history shows two MERGE operations. Deliveries updated one row and inserted two at version 5. Sales updated five rows and deleted one at version 7 because Barcelona sold its last 40 units of amoxicillin. The retry produced no additional MERGE.

![Delta history and row counts for deliveries at version 5 and sales at version 7](docs/databricks-delta-history.png)

[View the PySpark code for inspecting Delta history and MERGE metrics](docs/databricks-history-code.png)

## One notebook, two environments

All sample data is in [FarmaXarxa.ipynb](FarmaXarxa.ipynb). The saved notebook outputs come from Windows. The screenshots above come from Databricks Free Edition. Both runs ended with 605 units across nine product–city pairs.

### VS Code on Windows

Open this folder in VS Code with the Python and Jupyter extensions. Setup requires Python 3.11, uv and a JDK with java and javac on PATH. The local run used Python 3.11.5, JDK 11, PySpark 3.5.5 and Delta Lake 3.3.2.

1. Run `.\preparar.ps1` in PowerShell once to create the environment and download dependencies.
2. Open the notebook, select `.venv\Scripts\python.exe` as the kernel and leave `CATALOG` and `SCHEMA` empty.
3. Restart the kernel and select **Run All**. Alternatively, run `.\.venv\Scripts\python.exe ejecutar.py` to save fresh outputs after a successful run.

The Windows adapter uses inherited file permissions. A winutils warning is expected. Each local run stores its tables in a new folder under `.local/`.

### Databricks

1. In **Workspace**, right-click a folder, select **Import** and choose [FarmaXarxa.ipynb](FarmaXarxa.ipynb). [Databricks import instructions](https://docs.databricks.com/aws/en/notebooks/notebook-export-import)
2. Attach Python compute with PySpark and Delta Lake. Use an existing sandbox where you can create and modify tables. The Windows setup files are only for local use.
3. Set `CATALOG` and `SCHEMA` in the first code cell to your sandbox names. Clear the saved outputs, then select **Run All**.
4. Check that the first output says **Databricks** and shows two qualified table names. Each run creates a fresh pair named `fx_stock_<id>` and `fx_sales_<id>`. They remain available for inspection. Keep track of these names if you want to remove the test tables later.

### Verify the result

Look for this line in the **last cell** of a fresh run.

```text
OK · 605 unidades · 9 claves · Barcelona 120 → 90 → 90
```

- **Section 1** collapses exact duplicates and rejects conflicting IDs or invalid quantities.
- **Section 3** expects the first write to fail. The notebook checks the rejection, then adds melatonin once with schema evolution enabled.
- **Section 5** runs the same batch twice. The rows and Delta version must match across both attempts. Missing stock, excess demand and a changed batch are tested separately.
- **Section 6** compares Delta versions. The 40 units of amoxicillin in Barcelona sell out, so the row disappears. All changes must match the six product–city sales totals.

## Why did the original export show 630 units?

The two identical melatonin rows in Girona account for the extra 25 units. Starting with a clean schema gives **565 + 25 − 55 + 190 − 120 = 605**.

[Compare the original inventory](docs/inventari-original.png), rendered locally from the HTML saved in cell 43 of the original Databricks notebook.

## Scope of the retry

The sales MERGE writes a batch ID and a fingerprint of the ordered sales to the updated rows alongside their balances. An identical retry skips the write. This teaching example assumes one writer, one batch and at least one updated row that can retain the marker. It rejects a second batch or a sale that would leave no updated row to carry the marker.

Deliveries and price adjustments can still accumulate if their cells are repeated. The exercise keeps one cost and expiry date per product and city. A delivery replaces both for the entire balance.
