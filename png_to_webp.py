import csv
import re
import unicodedata
from pathlib import Path

from PIL import Image, ImageOps


md_path = Path("imagens.md")
csv_path = Path("imagens.csv")
pasta_origem = Path("input_png")
pasta_destino = Path("out_webp")

qualidade = 100
largura_max = 768
altura_max = 512

coluna_titulo = "filename"
main_key = "origem-verificada"


def menu1():
    print()
    print("1 - Primeira versão")
    print("2 - Nova versão")

    entrada = input("Digite o número: ").strip()

    if not entrada.isdigit():
        return None

    return int(entrada)
def menu2():
    print()
    print("1 - Todos")
    print("2 - Apenas índices específicos")

    entrada = input("Digite o número: ").strip()

    if not entrada.isdigit():
        return None

    return int(entrada)


def limpar_filename(filename):
    nome = Path(str(filename).strip()).stem
    nome = re.sub(
        r"^.+?-\d+-",
        "",
        nome
    )
    nome = re.sub(
        r"-[^-]+-\d+$",
        "",
        nome
    )

    return nome.strip("-")


def extrair_campo_md(block, rotulo_regex):
    resultado = re.search(
        rf"\*\*{rotulo_regex}:\*\*\s*\n(.*?)(?=\n\*\*|\Z)",
        block,
        flags=re.DOTALL | re.IGNORECASE
    )

    if not resultado:
        return ""

    return resultado.group(1).strip()


def converter_md_para_csv():
    if not md_path.exists():
        raise FileNotFoundError(
            f'Arquivo Markdown não encontrado: "{md_path}"'
        )

    with md_path.open(
        "r",
        encoding="utf-8"
    ) as arquivo:
        content = arquivo.read()

    blocks = re.split(
        r"\n(?=## IMAGE \d+)",
        content.strip()
    )

    rows = []

    for block in blocks:
        image_match = re.search(
            r"## IMAGE\s+(\d+)",
            block
        )

        if not image_match:
            continue

        filename_original = extrair_campo_md(
            block,
            r"FILENAME"
        )

        filename = limpar_filename(
            filename_original
        )

        title = extrair_campo_md(
            block,
            r"Title"
        )

        alt_text = extrair_campo_md(
            block,
            r"Alt Text.*?"
        )

        rows.append({
            "image": image_match.group(1).strip(),
            "filename": filename,
            "title": title,
            "alt_text": alt_text,
        })

    if not rows:
        raise ValueError(
            f'Nenhuma imagem encontrada em "{md_path}".'
        )

    with csv_path.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as arquivo:
        writer = csv.DictWriter(
            arquivo,
            fieldnames=[
                "image",
                "filename",
                "title",
                "alt_text"
            ]
        )

        writer.writeheader()
        writer.writerows(rows)

    print(f"CSV criado a partir do Markdown: {csv_path}")


def pedir_indices():
    entrada = input(
        "Digite os índices separados por vírgula "
        "(ex.: 0,13,17,18): "
    ).strip()

    if not entrada:
        return set()
    indices = set()

    for parte in entrada.split(","):
        parte = parte.strip()

        if parte.isdigit():
            indices.add(int(parte))
        else:
            print(f'Valor ignorado: "{parte}"')

    return indices

def carregar_csv():
    if not csv_path.exists():
        converter_md_para_csv()

    with csv_path.open(
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as arquivo:
        reader = csv.DictReader(arquivo)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or [])

    if not fieldnames:
        raise ValueError("O CSV está vazio ou sem cabeçalho.")

    if coluna_titulo not in fieldnames:
        raise ValueError(
            f'A coluna "{coluna_titulo}" não foi encontrada no CSV.'
        )
    
    return rows, fieldnames


def garantir_coluna_version(rows, fieldnames):
    alterou = False

    if "version" not in fieldnames:
        fieldnames.append("version")

        for row in rows:
            row["version"] = "0"

        alterou = True

    else:
        for row in rows:
            valor = str(row.get("version", "")).strip()

            if not valor:
                row["version"] = "0"
                alterou = True

    return rows, fieldnames, alterou


def salvar_csv(rows, fieldnames):
    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as arquivo:
        writer = csv.DictWriter(
            arquivo,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(rows)


def obter_versao(row, indice):
    valor = str(row.get("version", "0")).strip() or "0"

    try:
        versao = int(valor)
    except ValueError as erro:
        raise ValueError(
            f'Versão inválida na linha de índice {indice}: "{valor}"'
        ) from erro

    if versao < 0:
        raise ValueError(
            f"A versão da linha de índice {indice} não pode ser negativa."
        )

    return versao


def to_kebab(texto):
    texto = str(texto).strip().lower()
    texto = unicodedata.normalize("NFKD", texto)

    texto = "".join(
        caractere
        for caractere in texto
        if not unicodedata.combining(caractere)
    )

    texto = re.sub(r"[^a-z0-9]+", "-", texto)
    texto = re.sub(r"-+", "-", texto)

    return texto.strip("-")


def montar_nome_saida(main_key, titulo, indice, versao):
    titulo_kebab = to_kebab(titulo)

    if not titulo_kebab:
        titulo_kebab = "sem-titulo"

    return (
        f"{main_key}-"
        f"{indice}-"
        f"{titulo_kebab}-"
        f"vulcanet-"
        f"{versao}.webp"
    )


def extrair_indice_png(arq):
    stem = arq.stem.strip()

    if stem.isdigit():
        return int(stem)

    padrao = rf"^{re.escape(main_key)}-(\d+)(?:-\d+)?$"

    resultado = re.fullmatch(
        padrao,
        stem,
        flags=re.IGNORECASE
    )

    if resultado:
        return int(resultado.group(1))

    return None


def listar_pngs_validos():
    if not pasta_origem.exists():
        raise FileNotFoundError(
            f'Pasta de origem não encontrada: "{pasta_origem}"'
        )

    arquivos_encontrados = []

    for arq in pasta_origem.iterdir():
        if not arq.is_file():
            continue

        if arq.suffix.lower() != ".png":
            continue

        indice = extrair_indice_png(arq)

        if indice is None:
            print(f"Nome de PNG ignorado: {arq.name}")
            continue

        arquivos_encontrados.append((arq, indice))

    arquivos_encontrados.sort(
        key=lambda item: (
            item[1],
            item[0].name.lower()
        )
    )

    arquivos_unicos = []
    indices_encontrados = {}

    for arq, indice in arquivos_encontrados:
        if indice in indices_encontrados:
            primeiro_arquivo = indices_encontrados[indice]

            print(
                f'PNG ignorado: "{arq.name}". '
                f'O índice {indice} já está sendo usado por '
                f'"{primeiro_arquivo.name}".'
            )

            continue

        indices_encontrados[indice] = arq
        arquivos_unicos.append((arq, indice))

    return arquivos_unicos


def converter_png_para_webp(origem, destino):
    with Image.open(origem) as img:
        tem_alpha = (
            img.mode in ("RGBA", "LA")
            or (
                img.mode == "P"
                and "transparency" in img.info
            )
        )

        if tem_alpha:
            img = img.convert("RGBA")
        else:
            img = img.convert("RGB")

        img = ImageOps.fit(
            img,
            (largura_max, altura_max),
            method=Image.Resampling.LANCZOS
        )

        img.save(
            destino,
            format="WEBP",
            quality=qualidade
        )


def processar_imagens(
    modo="primeira",
    indices_especificos=None
):
    pasta_destino.mkdir(
        parents=True,
        exist_ok=True
    )

    rows, fieldnames = carregar_csv()

    rows, fieldnames, alterou_csv = garantir_coluna_version(
        rows,
        fieldnames
    )

    if alterou_csv:
        salvar_csv(rows, fieldnames)
        print('Coluna "version" criada ou preenchida com 0.')

    arquivos_png = listar_pngs_validos()

    if not arquivos_png:
        print("Nenhum PNG válido encontrado.")
        return

    quantidade_processada = 0
    atualizou_version = False

    for arq_png, indice in arquivos_png:
        if (
            indices_especificos is not None
            and indice not in indices_especificos
        ):
            continue

        indice_csv = indice - 1

        if indice_csv < 0 or indice_csv >= len(rows):
            print(
                f'Sem linha correspondente no CSV para '
                f'"{arq_png.name}". '
                f'Índice da imagem: {indice}. '
                f'Índice no CSV: {indice_csv}. '
                f'Total de linhas no CSV: {len(rows)}.'
            )
            continue

        row = rows[indice_csv]

        titulo = str(
            row.get(coluna_titulo, "")
        ).strip()

        if not titulo:
            print(
                f'Arquivo ignorado: "{arq_png.name}". '
                f'A coluna "{coluna_titulo}" está vazia '
                f'na linha de índice {indice}.'
            )
            continue

        try:
            versao_atual = obter_versao(
                row,
                indice
            )
        except ValueError as erro:
            print(f"Erro: {erro}")
            continue

        if modo == "primeira":
            nova_versao = versao_atual

        elif modo == "reprocessar":
            nova_versao = versao_atual + 1

        else:
            raise ValueError(
                f'Modo inválido: "{modo}"'
            )

        nome_saida = montar_nome_saida(
            main_key=main_key,
            titulo=titulo,
            indice=indice,
            versao=nova_versao
        )

        caminho_saida = pasta_destino / nome_saida

        try:
            converter_png_para_webp(
                origem=arq_png,
                destino=caminho_saida
            )
        except Exception as erro:
            print(
                f'Erro ao processar "{arq_png.name}": {erro}'
            )
            continue

        if modo == "reprocessar":
            row["version"] = str(nova_versao)
            atualizou_version = True

        quantidade_processada += 1

        print(
            f"{arq_png.name} -> {nome_saida}"
        )

    if atualizou_version:
        salvar_csv(rows, fieldnames)
        print("CSV atualizado com as novas versões.")

    if quantidade_processada == 0:
        print("Nenhuma imagem foi processada.")
    else:
        print()
        print(
            f"Processamento concluído: "
            f"{quantidade_processada} imagem(ns)."
        )


def main():
    try:
        opcao_principal = menu1()

        if opcao_principal == 1:
            processar_imagens(
                modo="primeira",
                indices_especificos=None
            )

        elif opcao_principal == 2:
            opcao_secundaria = menu2()

            if opcao_secundaria == 1:
                processar_imagens(
                    modo="reprocessar",
                    indices_especificos=None
                )

            elif opcao_secundaria == 2:
                indices = pedir_indices()

                if not indices:
                    print("Nenhum índice válido informado.")
                    return

                processar_imagens(
                    modo="reprocessar",
                    indices_especificos=indices
                )

            else:
                print("Opção inválida.")

        else:
            print("Opção inválida.")

    except (
        FileNotFoundError,
        ValueError,
        PermissionError
    ) as erro:
        print(f"Erro: {erro}")

    except KeyboardInterrupt:
        print("\nOperação cancelada pelo usuário.")


if __name__ == "__main__":
    main()