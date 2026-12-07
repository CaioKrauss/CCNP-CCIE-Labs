# LAB 29 — BGP Peering Security

**Resultado: Maximum-Prefix provocou CEASE; peering recuperado com limite 10/75; TTL Security e MD5 configurados nos dois peers; sessão final Established.** A policy RPKI do LAB28 permaneceu aplicada. Senhas em claro e valores armazenados de MD5 foram removidos de todos os arquivos publicados.

## Topologia e endereçamento

```text
R1 IOS7200 AS65101 -- XR1 IOS XRv 6.3.1 AS65000 -- XR2 IOS XRv 6.3.1 AS65000 -- R2 IOS7200 AS65102
Lo0 3.3.3.3/32        Lo0 1.1.1.1/32              Lo0 2.2.2.2/32              Lo0 4.4.4.4/32
```

| Enlace | Lado esquerdo | Lado direito |
|---|---|---|
| R1–XR1 | R1 Fa0/0 10.0.13.1/30 | XR1 Gi0/0/0/1 10.0.13.2/30 |
| XR1–XR2 principal | XR1 Gi0/0/0/0 10.0.12.1/30 | XR2 Gi0/0/0/0 10.0.12.2/30 |
| XR1–XR2 adicional herdado | XR1 Gi0/0/0/2 10.0.12.5/30 | XR2 Gi0/0/0/2 10.0.12.6/30 |
| XR2–R2 | XR2 Gi0/0/0/1 10.0.24.1/30 | R2 Fa0/0 10.0.24.2/30 |

O enlace adicional e endereços de interfaces foram confirmados na coleta atual. O cenário herda IS-IS, MPLS/LDP/SR e serviços anteriores; não é uma instalação limpa. AS dos peers e router IDs também aparecem na CLI histórica. Os endereços de loopback são os usados neste ambiente isolado.

## Proteções complementares

Maximum-Prefix limita o volume de anúncios no peering. GTSM usa o TTL recebido para verificar proximidade compatível com o vizinho esperado ([RFC 5082](https://www.rfc-editor.org/rfc/rfc5082.html)). TCP MD5 autentica segmentos TCP com uma chave compartilhada; não cifra o conteúdo BGP ([RFC 2385](https://www.rfc-editor.org/rfc/rfc2385.html), mecanismo histórico posteriormente substituído na série RFC pelo TCP-AO). Este lab valida o mecanismo MD5 disponível nos equipamentos usados.

## 1. Maximum-Prefix: limite e falha real

No XR2, vizinho eBGP 10.0.24.2 AS65102, AF IPv4 unicast:

```text
maximum-prefix 2 75
```

A saída de 04/12 04:20:32 UTC ainda mostrava Established, 1 prefixo aceito, máximo 2 e aviso em 75%. Após os anúncios de teste, às 04:20:58:

```text
BGP state = Idle
Maximum prefixes allowed 2
Threshold for warning message 75%, restart interval 0 min
Last reset 00:00:06, due to Peer exceeding maximum prefix limit (CEASE notification sent - maximum number of prefixes reached)
Peer had exceeded the max. no. of prefixes configured.
Error Code: maximum number of prefixes reached
```

O limite 2 é o teto configurado; 75 é percentual de aviso, não 75 prefixos. O CEASE e seu motivo comprovam a proteção por limite, sem depender apenas da interpretação de Idle. A CLI completa está nos outputs históricos.

## 2. Recuperação

Foram removidos no R2 os anúncios `203.0.113.101/32`, `.102/32` e `.103/32` e as estáticas correspondentes para Null0; o XR2 passou para `maximum-prefix 10 75`. A limpeza é relatada pelo usuário nesta solicitação e foi orientada no histórico; **a execução literal dos comandos no R2 não foi colada**. O snapshot atual confirma ausência desses três anúncios/estáticas. A saída posterior do XR2 confirma máximo 10 e Established.

O roteiro de geração/limpeza está em [RECONSTRUCAO.md](RECONSTRUCAO.md), identificado como reconstrução. O histórico registra resets administrativos posteriores; não confundir o último reset após `clear bgp` com a causa do primeiro CEASE por excesso de prefixos.

## 3. GTSM

Recortes da configuração atual coletada:

```text
! XR2
router bgp 65000
 neighbor 10.0.24.2
  ttl-security
! R2
router bgp 65102
 neighbor 10.0.24.1 ttl-security hops 1
```

O output histórico `show bgp neighbors 10.0.24.2` mostra `TTL security is configured` e Established. Isso comprova habilitação e coexistência operacional. Não foi feito teste negativo com TTL baixo nem captura do TTL dos segmentos BGP; não apresentar proteção contra um ataque como ensaio executado.

## 4. TCP MD5 e BADAUTH transitório

O usuário colou os filtros de running-config dos dois peers. As linhas publicadas conservam o comando e removem o material de autenticação:

```text
! R2 — histórico
 neighbor 10.0.24.1 password <REDACTED>
! XR2 — histórico
  password encrypted <REDACTED>
```

Às 04:23:56 UTC houve:

```text
%IP-TCP-3-BADAUTH : Invalid MD5 digest from 10.0.24.2:26796 to 10.0.24.1:179
```

O erro prova rejeição de uma assinatura naquele momento. É compatível com a transição de configuração entre os peers, mas o log isolado não identifica exatamente a causa. Após os dois lados configurados, às 04:25:30:

```text
BGP state = Established, up for 00:00:59
Policy for incoming advertisements is LAB28-RPKI-IN
Maximum prefixes allowed 10
Threshold for warning message 75%, restart interval 0 min
TTL security is configured
```

Os shows de senha dos dois lados e o Established posterior sustentam a recuperação com MD5. A coleta atual também confirma ambos configurados. Nenhuma senha nem valor cifrado foi usado como conteúdo de documentação pública.

## Resultado e limites

| Verificação | Conclusão |
|---|---|
| Excesso de prefixos | CEASE por maximum-prefix comprovado |
| Recuperação | Established com teto 10/75 |
| GTSM | Configurado nos dois lados; sessão operacional |
| MD5 | Configurado nos dois lados, BADAUTH histórico e recuperação |
| RPKI | LAB28-RPKI-IN preservada; 0 prefixes accepted do peer na saída final |
| Startup/reboot | Persistência não verificada nesta coleta |

Não houve ensaio de ataque, teste negativo de TTL, medição de convergência ou captura TCP MD5 em PCAP. Os prints enviados na conversa pertencem ao LAB27; não foram inventadas imagens para LAB28/29.

## Comandos de revisão

```text
show bgp neighbors 10.0.24.2
show running-config router bgp 65000
show ip bgp neighbors 10.0.24.1
show ip bgp summary
```

Nos dois primeiros comandos use XR2; nos demais, R2. Configuração, limite de prefixos, motivo do reset e estado atual devem ser interpretados em conjunto. Antes de compartilhar qualquer running-config, ocultar senha e hash/cifra armazenada.

## Fontes e arquivos

Fonte principal: [conversa Análise BGP LU](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b). Os IDs de mensagem em outputs permitem rastrear cada trecho; acesso à conversa depende da conta. Documentado em 06/12/2026.

- [CLI histórica integral deste lab](outputs/historical-cli.txt): somente mensagens coladas pelo usuário, sanitizadas.
- [Índice estruturado das mensagens](outputs/source-index.json).
- [Configurações e cobertura temporal](configs/README.md).
- [Quatro running-configs completos atuais e diagnósticos](../../09-Automation/snapshots/LAB27-29-2026-12-06/).
- [Roteiro reconstruído, não show run](RECONSTRUCAO.md).

Nenhuma resposta anterior do assistente foi tratada como saída coletada. Comandos sugeridos anteriormente só são chamados de aplicados quando há evidência CLI, configuração atual ou relato explícito, com a origem indicada.
