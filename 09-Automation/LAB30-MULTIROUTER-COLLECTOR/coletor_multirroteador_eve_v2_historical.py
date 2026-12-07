"""Coletor de comandos de leitura para consoles Cisco IOS no EVE-NG.

Execute no Windows, dentro da pasta do projeto:
    py coletor_multirroteador_eve.py

Dependencia: telnetlib3
ATENCAO: Telnet nao e criptografado. Use apenas na rede isolada do laboratorio.
"""

import asyncio
import re
from datetime import datetime
from pathlib import Path

import telnetlib3

EVE_HOST = "192.168.238.128"
ROTEADORES = {
"R1": 32776,
"XR1": 32777,
"XR2": 32778,
"R2": 32779,
}

LAB = "30"
COMANDOS = [
    "terminal length 0",
    "show running-config",
    "show bgp summary",
    "show route summary",
    "show mpls forwarding",
    "show isis neighbors",
]
# Ajuste o endereco de RPF acima para o RP ou source relevante ao seu lab.

PROMPT = re.compile(r"(?m)(?:^|\n)([A-Za-z0-9_.:/()-]+[>#])\s*$")
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def limpar(texto):
    return ANSI.sub("", texto).replace("\r", "")


async def ler_ate_prompt(reader, timeout_total=25):
    """Le ate o prompt aparecer ao fim do buffer ou atingir o limite."""
    buffer = ""
    loop = asyncio.get_running_loop()
    limite = loop.time() + timeout_total
    while loop.time() < limite:
        try:
            trecho = await asyncio.wait_for(reader.read(4096), timeout=min(1.5, max(0.1, limite-loop.time())))
        except asyncio.TimeoutError:
            continue
        if not trecho:
            break
        buffer += trecho
        if PROMPT.search(limpar(buffer)):
            return limpar(buffer), True
        if len(buffer) > 500_000:
            return limpar(buffer), False
    return limpar(buffer), False


async def executar(reader, writer, comando, timeout=25):
    writer.write(comando + "\r\n")
    await writer.drain()
    saida, pronto = await ler_ate_prompt(reader, timeout)
    return saida, pronto


async def obter_prompt(reader, writer):
    """Solicita prompt varias vezes, tolerando console ocupado ou boot lento."""
    buffer = ""
    for tentativa in range(5):
        writer.write("\r\n")
        await writer.drain()
        resposta, achou = await ler_ate_prompt(reader, 12)
        buffer += resposta
        if achou:
            return resposta, True
        print(f"  Prompt pendente; tentativa {tentativa + 1}/5")
        await asyncio.sleep(2)
    return buffer, False


async def coletar(nome, porta, pasta, instante):
    arquivo = pasta / nome / f"{instante}.txt"
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    linhas = [f"Router: {nome}", f"Console: {EVE_HOST}:{porta}", f"Lab: {LAB}", f"Data: {datetime.now().isoformat(timespec='seconds')}", ""]
    writer = None
    status = "ERRO"
    try:
        reader, writer = await asyncio.wait_for(
            telnetlib3.open_connection(EVE_HOST, porta, connect_minwait=0.1), timeout=10
        )
        # Consoles podem despejar logs de boot. A primeira leitura e descartada.
        try:
            await asyncio.wait_for(reader.read(65536), timeout=2)
        except asyncio.TimeoutError:
            pass
        inicio, achou = await obter_prompt(reader, writer)
        if not achou:
            raise RuntimeError("Prompt nao identificado. Trecho final: " + repr(inicio[-300:]))
        prompt = PROMPT.search(inicio).group(1)
        linhas.append(f"Prompt inicial: {prompt}\n")
        if prompt.endswith(">"):
            resposta, achou = await executar(reader, writer, "enable", 12)
            if re.search(r"(?i)password:\s*$", resposta):
                raise RuntimeError("Enable solicitou senha; nao foi enviada nenhuma senha")
            if not achou or not PROMPT.search(resposta).group(1).endswith("#"):
                raise RuntimeError("Nao foi possivel entrar no modo privilegiado: " + repr(resposta[-250:]))
        # Altera somente a paginacao desta sessao, nao a configuracao persistente.
        saida, ok = await executar(reader, writer, "terminal length 0", 12)
        if not ok or "% Invalid input" in saida:
            raise RuntimeError("Falha ao desabilitar paginacao: " + repr(saida[-250:]))
        for comando in COMANDOS:
            saida, ok = await executar(reader, writer, comando, 35)
            linhas.append(f"===== {comando} | {'OK' if ok else 'TIMEOUT/INCOMPLETO'} =====")
            linhas.append(saida.rstrip())
            linhas.append("")
            if not ok:
                raise RuntimeError(f"Timeout no comando {comando}; coleta interrompida para evitar respostas misturadas")
        status = "OK"
    except Exception as exc:
        linhas.append(f"ERRO: {type(exc).__name__}: {exc}")
        status = "ERRO"
    finally:
        if writer is not None:
            writer.close()
        arquivo.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"[{status}] {nome:5} {EVE_HOST}:{porta} -> {arquivo}")
    return status


async def main():
    instante = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    destino = Path(__file__).resolve().parent / "outputs" / LAB
    print(f"Coleta de {len(ROTEADORES)} roteadores | {LAB}")
    # Sequencial para reduzir carga no EVE-NG e facilitar troubleshooting.
    resultados = []
    for nome, porta in ROTEADORES.items():
        resultados.append(await coletar(nome, porta, destino, instante))
    print(f"\nFinalizado: {resultados.count('OK')} OK, {resultados.count('ERRO')} com erro.")
    print(f"Arquivos em: {destino}")
    print("Revise os outputs antes de publicar em repositorios publicos.")


if __name__ == "__main__":
    asyncio.run(main())