# ML Cars

[![Qualidade](https://github.com/giovanerfiora-svg/ml-cars/actions/workflows/ci.yml/badge.svg)](https://github.com/giovanerfiora-svg/ml-cars/actions/workflows/ci.yml)

Simule o preço de um carro usado em reais e compare dois cenários de ano, quilometragem e cilindrada. O mesmo modelo atende à página local, à API e ao processamento de arquivos CSV.

**Uso experimental.** A amostra contém apenas 29 registros, sem fonte, região ou data de venda documentadas. O erro absoluto médio na validação cruzada foi de **R$ 6.025,11**. Uma estimativa individual pode errar por mais. Para negociar um veículo, confira vendas recentes de modelos e versões equivalentes.

![Simulador com um veículo de 2019, 55 mil km e motor de 1,6 litro](assets/simulador.png)

## Início rápido

Use Python 3.12 a 3.14 e execute os comandos na raiz do projeto. A integração contínua verifica Python 3.12 no Linux e 3.14 no Windows.

### Windows com PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/app.py
```

### Linux e macOS

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/app.py
```

Abra [127.0.0.1:8000](http://127.0.0.1:8000). Ajuste os campos, clique em **Fixar preço para comparar** e altere a quilometragem. A tela mostra a diferença em reais. Use Ctrl+C para encerrar ou `--porta 8080` para trocar a porta.

O servidor Flask roda apenas na máquina local. Ele carrega o modelo ao iniciar. Reinicie o processo após modificar a base. Para os comandos seguintes, use o Python do ambiente virtual. No PowerShell, substitua `python` por `.\.venv\Scripts\python.exe` se o ambiente estiver desativado.

## Consultas no terminal

```sh
python src/predict.py --ano 2019 --km 55000 --potencia 1,6
python src/predict.py --entrada examples/veiculos.csv --saida previsoes.csv
```

Com a base incluída, a consulta individual retorna **R$ 56.863,89**. Sem argumentos, o programa solicita os campos no terminal.

O [exemplo de lote](examples/veiculos.csv) contém o cabeçalho `ano,km,potencia`. A saída mantém a ordem e acrescenta `preco_estimado`. O comando exige um arquivo de saída novo. Se um registro falhar, o lote inteiro é recusado.

## API local

| Método | Rota | Resposta |
| --- | --- | --- |
| GET | `/api/modelo` | Faixas, versão do formato, assinatura dos dados e métricas |
| POST | `/api/estimar` | Preço, moeda, erro médio e identificação da base |

Com o servidor em execução, abra outro terminal PowerShell.

```powershell
$carro = @{ ano = 2019; km = 55000; potencia = 1.6 } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/estimar -ContentType application/json -Body $carro
```

A API aceita exatamente os três campos do exemplo. Os códigos de erro são 400 para estrutura incorreta, 413 para corpo acima de 4 KiB, 415 para mídia diferente de JSON e 422 para valores inválidos ou fora da amostra. O campo `erro` traz a orientação.

## Dados e limites

O arquivo de treino usa UTF-8, vírgula entre campos e ponto decimal. A ordem das colunas é obrigatória.

```csv
ano,km,potencia,preco
2018,80000,1.6,45000
```

| Campo | Significado adotado | Faixa da amostra original |
| --- | --- | --- |
| `ano` | Ano do modelo, inteiro | 2008 a 2023 |
| `km` | Distância percorrida em quilômetros | 10.000 a 160.000 |
| `potencia` | Cilindrada em litros, inferida dos valores e exemplos originais | 1,0 a 2,0 |
| `preco` | Valor de venda em reais, usado apenas no treino e na avaliação | 22.000 a 84.000 |

O nome histórico `potencia` mantém a compatibilidade com o CSV. Informe litros, por exemplo 1,6. Uma base com potência em cavalos exige outro contrato e novo treino.

A leitura recusa valores ausentes, não finitos, vendas duplicadas e campos inconsistentes. As consultas usam os extremos de cada atributo da base ativa. Mesmo dentro desses limites, uma combinação específica pode ter poucos exemplos ou nenhum.

### Trabalhar com dados próprios

Mantenha arquivos privados em `data/local/`, diretório ignorado pelo Git. No PowerShell, crie uma cópia para experimentar apenas na primeira vez.

```powershell
New-Item -ItemType Directory -Force data/local
if (!(Test-Path data/local/treino.csv)) { Copy-Item data/cars.csv data/local/treino.csv }
python src/add_data.py --dados data/local/treino.csv --modelo models/local.json
python src/app.py --dados data/local/treino.csv --modelo models/local.json
```

Para um estudo real, use uma base própria de procedência conhecida e separe as vendas de teste **antes** do treino. Reserve de preferência um período posterior, sem repetir perfis entre os conjuntos. Ambos os CSVs precisam das quatro colunas, incluindo o preço observado.

```sh
python src/validate.py --dados data/local/treino.csv --teste data/local/vendas_novas.csv
```

O comando mede a fração atendida, conta registros fora da faixa e calcula MAE e RMSE apenas nas vendas cobertas. Com cobertura zero, as métricas ficam nulas. Se houver perfis em comum, o programa recusa a avaliação para evitar contaminação. O comando preserva os dois arquivos.

`add_data.py` sem argumentos **altera o CSV versionado**. Use um escritor por vez. A atualização valida e treina com a nova venda antes de substituir o CSV. Se a gravação posterior do modelo falhar, a próxima consulta pelo terminal detecta a mudança e retreina.

## Avaliação reproduzível

A regressão linear usa os três atributos sem o preço de venda. A validação divide os perfis em cinco partes com `GroupKFold`, embaralhamento e semente 42. Cada venda recebe uma previsão de um modelo que não viu seu perfil. A referência usa a mediana dos preços de treino de cada divisão. As métricas globais reúnem todas as previsões fora do treino.

| Método | MAE | RMSE | R² |
| --- | ---: | ---: | ---: |
| Regressão linear | R$ 6.025,11 | R$ 8.184,39 | 0,7703 |
| Mediana do treino | R$ 15.810,34 | R$ 18.446,80 | −0,1669 |

O [relatório em JSON](assets/metricas.json) registra o erro por parte e a assinatura SHA-256 da base normalizada. O gráfico usa as mesmas previsões. Resíduos positivos indicam que o modelo subestimou o valor observado.

![Previsões fora do treino e histograma dos resíduos](assets/grafico_residuos.png)

```sh
python src/load_data.py
python src/evaluate.py --json assets/metricas.json
python src/visualization.py --saida assets/grafico_residuos.png
python src/train.py
```

Após a avaliação, o treino final ajusta a regressão com todos os registros disponíveis. São necessários pelo menos cinco perfis, preços distintos e variação independente nos três atributos. O arquivo local `models/regressao.json` contém pesos, intercepto, limites, métricas e assinaturas de integridade. O programa recria o arquivo se estiver ausente, corrompido ou desatualizado. O antigo arquivo Joblib deixou de ser necessário.

## Desenvolvimento

```sh
python -m pytest -q
ruff check src tests
ruff format --check src tests
```

O [fluxo de integração](.github/workflows/ci.yml) também verifica o treino, a previsão em lote, a geração do gráfico e a atualização das métricas. As dependências diretas estão em `requirements.in`. Para atualizar as versões fixadas, use `uv pip compile requirements.in --universal --python-version 3.12 --output-file requirements.txt --no-header --no-annotate --upgrade` e rode os testes.

### Antes de usar em uma operação comercial

Colete vendas verificadas com data, região, marca, modelo, versão, câmbio e conservação. Revise as unidades e a autorização de uso dos dados. Meça cobertura e erro por segmento em períodos futuros. Defina tolerâncias para a decisão de negócio antes de aprovar o modelo.

[Licença MIT](LICENSE)
