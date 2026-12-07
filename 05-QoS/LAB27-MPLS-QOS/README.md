# LAB 27 — MPLS QoS: DSCP EF e MPLS TC

**Resultado: marcações observadas nos pacotes; remarcação pela policy e causalidade DSCP→TC não comprovadas.** A policy XR1 foi criada, mas sua aplicação falhou com NetIO Invalid argument. No IOS7200, a policy de saída ficou aplicada; a classe de voz permaneceu com zero pacotes nos pings locais.

## O que é e o que foi testado

DSCP identifica a classe no cabeçalho IP; EF usa o valor 46. O campo MPLS TC possui três bits e aparece neste Wireshark como EXP. Observar EF e TC5 no mesmo pacote prova a coexistência das marcações naquele ponto, mas não identifica qual equipamento ou policy as produziu. A distinção terminológica EXP/TC é descrita no [RFC 5462](https://www.rfc-editor.org/rfc/rfc5462.html).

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

## 1. XR1: criação da policy versus aplicação

O show running-config de 03/12 02:10:26 UTC registrou:

```text
policy-map LAB27-QOS
 class LAB27-VOICE
  set mpls experimental imposition 5
 !
 class LAB27-BE
  set mpls experimental imposition 0
 !
 class class-default
  set mpls experimental imposition 0
 !
 end-policy-map
```

[Recorte histórico completo](configs/XR1-policy-historical.txt). Houve uma primeira versão com class-default marcando 5, depois substituída pela versão acima. A existência da policy não significa que ela esteja vinculada à interface.

Ao aplicar `service-policy input LAB27-QOS` na Gi0/0/0/1, o commit falhou e reverteu a operação. O diagnóstico registrou:

```text
interface GigabitEthernet0/0/0/1
 service-policy input LAB27-QOS
!!% 'NetIO' detected the 'warning' condition 'Netio or a feature DLL returned:': Invalid argument
```

A tentativa `LAB27-DSCP-TEST`, com `set dscp ef` na class-default, falhou na mesma interface e com o mesmo erro. São falhas observadas neste XRv 6.3.1; não permitem afirmar que toda plataforma IOS XR rejeita QoS. O snapshot atual contém LAB27-QOS definida e não aplicada; LAB27-DSCP-TEST não está no running atual. O comando tentado `show qos interface GigabitEthernet0/0/0/0 output` também foi rejeitado pela CLI.

## 2. IOS7200: policy aplicada e contadores

R1 e R2 receberam ACL ICMP entre loopbacks, classe LAB27-VOICE e policy LAB27-MARK-DSCP na saída de FastEthernet0/0. A configuração atual confirma esses objetos. R1 também tem LAB27-MPLS definida, mas sem service-policy associada; sua presença não prova marcação MPLS.

| Evidência histórica | R1 → R2 | R2 → R1 |
|---|---|---|
| Ping com origem na loopback | 100/100, RTT 32/54/92 ms | 100/100, RTT 1/14/60 ms |
| LAB27-VOICE | 0 packets, 0 bytes | 0 packets, 0 bytes |
| Packets marked EF | 0 | 0 |
| class-default | 218 packets / 30952 bytes | 208 packets / 27058 bytes |

As ACLs eram `permit icmp host 3.3.3.3 host 4.4.4.4` no R1 e o inverso no R2. Apesar da conectividade, os contadores não sustentam que esses pings originados localmente passaram pela classificação pretendida. Não extrapolar esse comportamento para tráfego de trânsito sem testá-lo. Houve ainda um ping com sweep ativado por engano, encerrado com 1096/1096 respostas; isso não é um teste controlado de remarcação.

## 3. Prints reais do Wireshark

### Antes: DSCP 0

![Original: DSCP default 0; 3.3.3.3 para 4.4.4.4](images/01-dscp0.png)

Campo DS 0x00, DSCP CS0/default 0, ICMP de R1 para R2. Não mostra EF.

### Geração de tráfego com ToS 184

![Original: prompt de ping com Type of service 184](images/02-ping-tos184.png)

184 decimal = 0xb8, correspondente a DSCP 46 com ECN 0. Esse recorte mostra a escolha do ToS, mas não o diálogo completo do ping nem o prompt com hostname. Portanto, não atribuir por ele sozinho a origem do comando a um roteador específico.

### EF 46 em IP

![Original: DSCP EF 46, 3.3.3.3 para 4.4.4.4](images/03-dscp-ef46.png)

O pacote IP apresenta DS field 0xb8 e Expedited Forwarding (46). É evidência direta de EF, não de remarcação pela policy.

### TC5 no MPLS

![Original: frame 2816 com label 16003 e EXP 5](images/04-mpls-tc5.png)

Frame 2816, label 16003, EXP/TC 5, S=1 e TTL MPLS 254; IP 4.4.4.4 → 3.3.3.3, portanto sentido R2 → R1. O label é o observado, não um valor fixo de projeto.

### EF e TC5 no mesmo pacote

![Original: mesmo pacote com MPLS TC5 e IP EF46](images/05-same-packet-ef46-tc5.png)

O recorte expande simultaneamente MPLS (label 16003, TC5) e IP (4.4.4.4 → 3.3.3.3, DSCP EF46). **Não confundir com o print anterior de IP EF no sentido R1 → R2.** Os arquivos são cópias intactas dos PNGs anexados, com nomes originais e SHA-256 no [manifesto](images/manifest.json).

## Limites e revisão

- Comprovado: policy XR1 criada; commits de aplicação rejeitados; policy IOS aplicada; contadores zero na classe; pings bem-sucedidos; DSCP0, EF46, TC5 e EF/TC5 simultâneos.
- Não comprovado: remarcação efetiva pela policy, mapeamento causal DSCP→TC, filas/prioridade sob congestionamento, QoS fim a fim e modelos uniform/pipe/short-pipe.
- Não foi recuperado arquivo PCAP/PCAPNG; há prints originais, sem reconstrução visual. O ponto exato de captura não está identificado em todos os recortes.
- Para fechar a lacuna seria necessário tráfego de trânsito controlado e comparação antes/depois com contadores e captura nos pontos de imposição. Esse teste não foi executado nesta publicação.

## Comandos úteis

```text
show running-config policy-map LAB27-QOS
show configuration failed
show policy-map interface FastEthernet0/0
show access-lists LAB27-VOICE-TRAFFIC
ping 4.4.4.4 source 3.3.3.3 repeat 100
```

Use show configuration failed dentro da sessão de configuração XR após um commit rejeitado. No Wireshark, `ip.dsfield.dscp == 46` identifica EF e `mpls.exp == 5` identifica o campo apresentado como EXP. A leitura simultânea dos cabeçalhos é a evidência principal deste lab.

## Fontes e arquivos

Fonte principal: [conversa Análise BGP LU](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b). Os IDs de mensagem em outputs permitem rastrear cada trecho; acesso à conversa depende da conta. Documentado em 06/12/2026.

- [CLI histórica integral deste lab](outputs/historical-cli.txt): somente mensagens coladas pelo usuário, sanitizadas.
- [Índice estruturado das mensagens](outputs/source-index.json).
- [Configurações e cobertura temporal](configs/README.md).
- [Quatro running-configs completos atuais e diagnósticos](../../09-Automation/snapshots/LAB27-29-2026-12-06/).
- [Roteiro reconstruído, não show run](RECONSTRUCAO.md).

Nenhuma resposta anterior do assistente foi tratada como saída coletada. Comandos sugeridos anteriormente só são chamados de aplicados quando há evidência CLI, configuração atual ou relato explícito, com a origem indicada.
