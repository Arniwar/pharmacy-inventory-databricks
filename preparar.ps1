$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if (!(Test-Path .venv/Scripts/python.exe)) {
        uv venv --python 3.11 .venv
        if ($LASTEXITCODE) { throw 'Error al crear el entorno' }
    }
    uv pip install --python .venv/Scripts/python.exe -r requirements.txt
    if ($LASTEXITCODE) { throw 'Error al instalar las dependencias' }
    New-Item -ItemType Directory -Force .local | Out-Null
    $jars = @{
        'delta-spark_2.12' = '4E92085D5D794CF949C50BB665B91384857CAD58680C2D0BFC9C7AD353E98E85'
        'delta-storage' = 'C096975A2CA97CCC9B4005AA5CCE16C9AC3903139D340DA6665B66ACE67D7C36'
    }
    foreach ($artifact in $jars.Keys) {
        $file = ".local/$artifact.jar"
        if (!(Test-Path $file)) {
            Invoke-WebRequest "https://repo.maven.apache.org/maven2/io/delta/$artifact/3.3.2/$artifact-3.3.2.jar" -OutFile $file
        }
        if ((Get-FileHash $file).Hash -ne $jars[$artifact]) { throw "Revisar $file" }
    }
    javac -cp ".venv/Lib/site-packages/pyspark/jars/*" -d .local WindowsLocalFS.java
    if ($LASTEXITCODE) { throw 'Error al compilar el adaptador local' }
} finally {
    Pop-Location
}
