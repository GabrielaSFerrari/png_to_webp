# Conversor de PNG para WEBP com Versionamento

Este projeto converte imagens `.png` para `.webp`, padronizando o tamanho final das imagens e renomeando os arquivos com base em informações de um arquivo CSV.

O script também controla versões das imagens por meio de uma coluna chamada `version` no CSV. Isso permite gerar novas versões de imagens reprocessadas sem sobrescrever necessariamente os arquivos anteriores.

---

## Funcionalidades

- Lê imagens `.png` de uma pasta de origem.
- Processa apenas arquivos PNG com nomes numéricos, como `0.png`, `1.png`, `2.png`.
- Usa um arquivo CSV para buscar o título de cada imagem.
- Gera nomes de arquivos em formato `kebab-case`.
- Converte imagens PNG para WEBP.
- Redimensiona e recorta as imagens para ficarem exatamente em `768x512`.
- Cria automaticamente a coluna `version` no CSV, caso ela não exista.
- Incrementa a versão de imagens reprocessadas.
- Permite reprocessar todas as imagens ou apenas índices específicos.

---

## Requisitos

Necessário instalar a biblioteca Pillow:

```bash
pip install pillow
```

As demais bibliotecas usadas no código já fazem parte da biblioteca padrão do Python:

- `csv`
- `re`
- `unicodedata`
- `pathlib`

---

## Estrutura esperada do projeto

A estrutura recomendada é:

```text
projeto/
│
├── png_to_webp.py
├── arquivo.csv
│
├── input_png/
│   ├── 0.png
│   ├── 1.png
│   ├── 2.png
│   └── ...
│
└── out_webp/
    └── arquivos.webp formatados
```

## Formato do CSV

O arquivo CSV precisa ter cabeçalho.

A coluna obrigatória é:

```text
Image Name
```

Exemplo de CSV:

```csv
Image Name
Telefone Fixo Branco
Telefone Fixo Preto
Telefone Fixo com Identificador
```

O programa usa a posição da linha no CSV para relacionar com o nome da imagem.

### Relação entre imagem e CSV

```text
0.png -> primeira linha de dados do CSV
1.png -> segunda linha de dados do CSV
2.png -> terceira linha de dados do CSV
```

Exemplo:

```csv
Image Name
Telefone Fixo Branco
Telefone Fixo Preto
Telefone Fixo com Identificador
```

Com os arquivos:

```text
telefone_fixo/
├── 0.png
├── 1.png
└── 2.png
```

A relação será:

| Arquivo PNG | Linha do CSV | Título usado |
|---|---:|---|
| `0.png` | 0 | `Telefone Fixo Branco` |
| `1.png` | 1 | `Telefone Fixo Preto` |
| `2.png` | 2 | `Telefone Fixo com Identificador` |

---

## Conversão e tamanho da imagem

Todas as imagens são convertidas para WEBP e ajustadas para:

```text
768x512
```

O código usa:

```python
ImageOps.fit(...)
```

Isso faz a imagem preencher exatamente o tamanho definido.

Importante: caso a imagem original tenha uma proporção diferente de `768x512`, partes da imagem podem ser cortadas para encaixar no formato final.

---

## Qualidade da imagem

A qualidade WEBP está configurada como:

```python
qualidade = 100
```

Isso gera arquivos com qualidade alta.

Se quiser arquivos menores, reduza esse valor.

Exemplo:

```python
qualidade = 85
```

Valores comuns:

| Valor | Resultado esperado |
|---:|---|
| `100` | Qualidade máxima, arquivo maior |
| `90` | Alta qualidade, tamanho menor |
| `80` | Boa qualidade, arquivo mais leve |
| `70` | Mais compressão, menor tamanho |

---

## Regras para os nomes dos arquivos PNG

O script só processa arquivos `.png` cujo nome seja numérico.

Arquivos aceitos:

```text
0.png
1.png
2.png
15.png
200.png
```

Arquivos ignorados:

```text
imagem.png
produto1.png
foto_2.png
teste.png
```

---

## Saída esperada

Após o processamento, os arquivos WEBP serão salvos na pasta:

```text
out_webp/
```

Exemplo:

```text
out_webp/
├── telefone-fixo-branco-0-0.webp
├── telefone-fixo-preto-1-0.webp
└── telefone-fixo-com-identificador-2-0.webp
```

---

## Exemplo completo de uso

### 1. Estrutura inicial

```text
projeto/
├── png_to_webp.py
├── arquivo.csv
└── input_png/
    ├── 0.png
    ├── 1.png
    └── 2.png
```

### 2. CSV inicial

```csv
Image Name
Telefone Fixo Branco
Telefone Fixo Preto
Telefone Fixo com Identificador
```

### 3. Executar o script

```bash
python png_to_wepb.py
```

### 4. Escolher a opção

```text
1 - Primeira Versão
2 - Versão n
Digite o numero: 1
```

### 5. Resultado

```text
Coluna "version" criada/preenchida com 0.
0.png -> telefone-fixo-branco-0-0.webp
1.png -> telefone-fixo-preto-1-0.webp
2.png -> telefone-fixo-com-identificador-2-0.webp
```

### 6. Arquivos gerados

```text
out_webp/
├── telefone-fixo-branco-0-0.webp
├── telefone-fixo-preto-1-0.webp
└── telefone-fixo-com-identificador-2-0.webp
```

### 7. CSV atualizado

```csv
Image Name,version
Telefone Fixo Branco,0
Telefone Fixo Preto,0
Telefone Fixo com Identificador,0
```

---

## Cuidados importantes

- Não remova a coluna `Image Name` do CSV.
- Mantenha os nomes dos PNGs como números.
- Verifique se cada PNG possui uma linha correspondente no CSV.
- Use Python 3.10 ou superior.
- Instale a biblioteca Pillow antes de executar.
- Lembre-se de que as imagens podem ser cortadas para atingir exatamente `768x512`.