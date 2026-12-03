# LAB 26 — EVPN VPWS | IOS XR 6.3.1 em EVE-NG

**Controle validado; data plane não validado.** O histórico do laboratório registra BGP EVPN Established, Route Type 1 recebida e xconnect EVPN UP, mas pings CE–CE com 0% de sucesso. A troca para VPWS LDP apresentou a mesma falha relatada. A coleta atual confirma o xconnect **LDP** UP nos dois PEs e contadores L2VPN zerados; não constitui uma nova validação do xconnect EVPN.

Publicação em 02/12/2026, America/Sao_Paulo. Coleta dos consoles entre 22:56 e 22:57; os equipamentos registram 03/12/2026, 01:56–01:57 UTC. Relógios não auditados.

## Escopo e integridade das evidências

Foram coletados os quatro `show running-config` completos diretamente dos consoles EVE-NG, além de estados operacionais e mudanças históricas dos commits IOS XR. O estado ativo já era o teste LDP. Não houve alteração de configuração, rollback, commit, gravação de startup-config ou reboot durante a coleta. Apenas ajustes de paginação/largura do terminal e comandos de consulta.

**A publicação ainda não é integral:** os prints originais do Wireshark e os logs brutos históricos de EVPN Route Type 1, xconnect EVPN UP e ping 0% não vieram no histórico acessível. Não foram recriados nem substituídos por imagens ilustrativas. Os resultados históricos abaixo estão identificados como relatos, separados das saídas reais coletadas agora. Consulte [pendências e proveniência](EVIDENCIAS-PENDENTES.md).

## Topologia

```mermaid
flowchart LR
    R1["R1 — CE\n172.26.0.1/30"] ---|"Fa0/0.260 ↔ Gi0/0/0/1.260\n802.1Q VLAN 260"| XR1["XR1 — PE\nLo0 1.1.1.1/32"]
    XR1 ---|"Gi0/0/0/0 — principal\n10.0.12.1/30 ↔ 10.0.12.2/30"| XR2["XR2 — PE\nLo0 2.2.2.2/32"]
    XR1 ---|"Gi0/0/0/2 — alternativo\n10.0.12.5/30 ↔ 10.0.12.6/30"| XR2
    XR2 ---|"Gi0/0/0/1.260 ↔ Fa0/0.260\n802.1Q VLAN 260"| R2["R2 — CE\n172.26.0.2/30"]
```

Diagrama lógico derivado das configurações, não uma captura do EVE-NG. XR1/XR2 utilizam AS 65000 e IS-IS com SR-MPLS. O serviço transporta Ethernet sobre MPLS; este LAB não utiliza VXLAN/VNI. Os equipamentos preservam configurações de outros laboratórios, inclusive L3 nas interfaces físicas CE–PE. Os arquivos completos não são templates mínimos.

| Elemento | XR1 / R1 | XR2 / R2 |
| --- | --- | --- |
| PE loopback | 1.1.1.1/32 | 2.2.2.2/32 |
| AC no PE | Gi0/0/0/1.260, l2transport | Gi0/0/0/1.260, l2transport |
| CE | Fa0/0.260, 172.26.0.1/30 | Fa0/0.260, 172.26.0.2/30 |
| VLAN | 260 | 260 |
| EVPN EVI | 260 | 260 |
| EVPN source / target | 10 / 20 | 20 / 10 |
| PW LDP alternativo | vizinho 2.2.2.2, PW ID 260 | vizinho 1.1.1.1, PW ID 260 |

## Configurações completas coletadas

- [R1 — running-config](configs/R1-running.cfg)
- [XR1 — running-config](configs/XR1-running.cfg)
- [XR2 — running-config](configs/XR2-running.cfg)
- [R2 — running-config](configs/R2-running.cfg)

Os quatro arquivos representam o estado ativo **LDP** no horário da coleta. Não são backups completos do estágio EVPN anterior. Integridade em [SHA256SUMS](SHA256SUMS), metadados em [manifest.json](evidence/manifest.json).

### CEs e attachment circuits

Trechos reais dos running-configs:

```cisco
! R1
interface FastEthernet0/0.260
 encapsulation dot1Q 260
 ip address 172.26.0.1 255.255.255.252
!
! R2
interface FastEthernet0/0.260
 encapsulation dot1Q 260
 ip address 172.26.0.2 255.255.255.252
```

Em ambos os PEs:

```cisco
interface GigabitEthernet0/0/0/1.260 l2transport
 encapsulation dot1q 260
 rewrite ingress tag pop 1 symmetric
```

O histórico de commits mostra que o `rewrite` foi acrescentado depois da criação do xconnect EVPN: XR1 commit 1000000062; XR2 commit 1000000025. Sua presença não comprova encaminhamento.

### EVPN VPWS recuperado dos commits reais

Os trechos abaixo foram recuperados com `show configuration commit changes`, sem executar rollback. Evidência original: [XR1 — histórico](evidence/XR1-history-cli.txt) e [XR2 — histórico](evidence/XR2-history-cli.txt). São mudanças confirmadas no histórico, não um running-config histórico completo. Os valores de RD/RT automáticos e labels EVPN não foram recuperados e não são presumidos.

XR1 — BGP no commit 1000000060; xconnect no 1000000061:

```cisco
router bgp 65000
 address-family l2vpn evpn
 !
 neighbor 2.2.2.2
  address-family l2vpn evpn
   route-policy PASS-ALL in
   route-policy PASS-ALL out
  !
 !
!
l2vpn
 xconnect group EVPN-VPWS
  p2p LAB26
   interface GigabitEthernet0/0/0/1.260
   neighbor evpn evi 260 target 20 source 10
```

XR2 — BGP no commit 1000000023; xconnect no 1000000024:

```cisco
router bgp 65000
 address-family l2vpn evpn
 !
 neighbor 1.1.1.1
  address-family l2vpn evpn
   route-policy PASS-ALL in
   route-policy PASS-ALL out
  !
 !
!
l2vpn
 xconnect group EVPN-VPWS
  p2p LAB26
   interface GigabitEthernet0/0/0/1.260
   neighbor evpn evi 260 target 10 source 20
```

O running-config atual mantém `remote-as 65000`, `update-source Loopback0` e a família BGP EVPN. `PASS-ALL` contém `pass`. A relação source/target é recíproca entre os PEs. O histórico relata a recepção de Route Type 1, mas o NLRI original não está disponível nesta publicação.

### Teste alternativo: VPWS LDP

Os commits XR1 1000000063 e XR2 1000000026 removeram `xconnect group EVPN-VPWS` e adicionaram o grupo abaixo. Estes trechos também estão nos running-configs atuais:

```cisco
! XR1
l2vpn
 pw-class LAB26-LDP
  encapsulation mpls
   protocol ldp
  !
 !
 xconnect group LAB26-LDP
  p2p VLAN260
   interface GigabitEthernet0/0/0/1.260
   neighbor ipv4 2.2.2.2 pw-id 260
    pw-class LAB26-LDP
```

```cisco
! XR2
l2vpn
 pw-class LAB26-LDP
  encapsulation mpls
   protocol ldp
  !
 !
 xconnect group LAB26-LDP
  p2p VLAN260
   interface GigabitEthernet0/0/0/1.260
   neighbor ipv4 1.1.1.1 pw-id 260
    pw-class LAB26-LDP
```

O estado operacional confirma sessão targeted LDP entre as loopbacks dos PEs. A troca da sinalização não equivale a trocar o transporte SR-MPLS do backbone. O usuário relatou a mesma falha de tráfego após a troca; não foi executado um novo ping nesta coleta.

## Resultados e logs

| Verificação | Resultado | Natureza da evidência |
| --- | --- | --- |
| BGP EVPN Established, RT1 recebida e xconnect EVPN UP | Controle validado no histórico | Relato da conversa; logs brutos pendentes |
| Ping R1 → R2, 172.26.0.1 → 172.26.0.2 | 0% no teste histórico | Pedido atual do usuário; saída bruta pendente |
| ARP 802.1Q VLAN 260 saindo do R1 | Observado no troubleshooting histórico | Print original pendente |
| Contadores L2VPN no estágio EVPN | Zerados segundo histórico | Saída histórica pendente |
| Teste LDP | Mesma falha relatada | Resposta do usuário: “msm coisa” |
| Xconnect LDP atual | UP; AC e PW UP em ambos | CLI coletada agora |
| Labels LDP atuais | XR1 local 24017/remoto 24011; XR2 inverso | CLI coletada agora |
| MTU de AC/PW LDP | 1500; local/remota iguais | CLI coletada agora |
| Contadores de AC/PW LDP | Pacotes e bytes recebidos/enviados = 0 em ambos | CLI coletada agora; snapshot, não delta |
| BGP EVPN atual | Sessão ativa, 0 prefixos recebidos; tabela sem rotas listadas | CLI após remoção do xconnect EVPN |
| Plataforma atual | IOS XRv Series 6.3.1; PID IOSXRV, VID V01 | `show version` e `show inventory` dos dois PEs |

Logs reais completos: [XR1](evidence/XR1-live-cli.txt), [XR2](evidence/XR2-live-cli.txt), [R1](evidence/R1-live-cli.txt), [R2](evidence/R2-live-cli.txt). Complementos de interfaces dos CEs: [R1](evidence/R1-history-cli.txt), [R2](evidence/R2-history-cli.txt).

Trecho real do XR1 no teste LDP, 01:56:20 UTC:

```text
Group LAB26-LDP, XC VLAN260, state is up; Interworking none
  AC: GigabitEthernet0/0/0/1.260, state is up
    Statistics:
      packets: received 0, sent 0
      bytes: received 0, sent 0
      drops: illegal VLAN 0, illegal length 0
  PW: neighbor 2.2.2.2, PW ID 260, state is up ( established )
```

Trecho selecionado: linhas intermediárias foram omitidas; o arquivo de CLI preserva a resposta integral. No XR1, `show interfaces Gi0/0/0/1.260` lista 78 pacotes de entrada e zero de saída, enquanto os contadores AC/PW são zero. Isso distingue os contadores da subinterface dos contadores L2VPN; não identifica sozinho o ponto exato de descarte.

Dois comandos de consulta inicialmente tentados não eram aceitos: `show l2vpn forwarding xconnect detail location 0/0/CPU0` e `show interfaces Ethernet0/0.260` nos CEs. As respostas de erro foram preservadas. O segundo foi corrigido para `FastEthernet0/0.260` no complemento. Rejeição de sintaxe não é prova de ausência do recurso.

## Troubleshooting dos pings 0%

1. **Origem e destino:** R1 e R2 usam 172.26.0.1/30 e 172.26.0.2/30 nas subinterfaces VLAN 260. O comando histórico proposto foi `ping 172.26.0.2 source 172.26.0.1`.
2. **Enlace e tag:** o histórico registra quadros ARP transmitidos por R1 com 802.1Q VLAN 260. Isso demonstra a emissão no ponto capturado; não prova entrega ao R2. A imagem e o ponto exato de captura precisam ser anexados para auditoria independente.
3. **Controle EVPN:** sessão BGP, RT1 e xconnect UP foram registrados no histórico. O estado UP de sinalização não garante que os quadros atravessem o serviço.
4. **Encaminhamento:** a falta de resposta ARP pode impedir que o CE envie os ICMPs ao destino. O relato de ausência de pacotes em outra captura não localiza o defeito sem conhecer o enlace e os filtros. Contadores L2VPN zerados reforçam a necessidade de verificar a passagem pelo AC/PW, mas um snapshot isolado não demonstra causalidade.
5. **Isolamento por LDP:** mantendo VLAN, CEs e backbone, a troca EVPN → LDP não resolveu o problema relatado. A coleta confirma LDP/AC/PW UP, MTUs coincidentes e contadores zerados. Isso enfraquece a hipótese de falha exclusiva de sinalização EVPN, sem excluir problemas comuns de plataforma, interfaces ou transporte.
6. **Plataforma:** a versão 6.3.1 isoladamente não identificava a família. A coleta agora fornece `cisco IOS XRv Series`, `IOS XRv Chassis`, `PID: IOSXRV` e imagem `xrvr-os-mbi-6.3.1/mbixrvr-rp.vm` em ambos. O nome do template e o arquivo de disco no host EVE-NG ainda não foram inspecionados.

## Hipótese de limitação do data plane

A [documentação Cisco para IOS XRv](https://developer.cisco.com/docs/modeling-labs/ios-xrv/) descreve L2 MPLS VPN ponto a ponto com controle estabelecido, mas sem encaminhamento, e distingue IOS XRv clássico de IOS XRv 9000. A identificação coletada é compatível com IOS XRv clássico; não estamos mais baseando essa distinção apenas no número 6.3.1.

**Inferência:** o comportamento observado é consistente com a limitação documentada. A referência trata da imagem no contexto CML e não constitui, por si só, uma certificação do arquivo exato usado no EVE-NG. A limitação permanece a hipótese principal, não uma prova exclusiva da causa neste ambiente. Não foi feito teste comparativo em plataforma com suporte L2VPN confirmado.

## Critério de encerramento

**Plano de controle: validado no histórico EVPN e diretamente na coleta LDP. Plano de dados: não validado; falha de conectividade relatada.** O LAB não deve ser apresentado como EVPN VPWS funcional ponta a ponta.

Para completar o registro, faltam os prints/pcap originais e os logs históricos. Para validar o data plane, seria necessário observar ARP request/reply atravessando o serviço, obter ping CE–CE bem-sucedido e correlacionar contadores/capturas nos dois sentidos em uma plataforma apropriada. Essa etapa não foi executada nesta publicação.
