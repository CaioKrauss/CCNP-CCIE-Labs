# LAB 24 — Inter-AS MPLS L3VPN: Options A, B e C adaptada

Registro consolidado em 01/12/2026, America/Sao_Paulo. Horários da CLI mantidos em UTC, sem auditoria dos relógios dos roteadores.

## Resultado do laboratório

**Option A com tráfego confirmado; Option B e Option C adaptada com pings nos dois sentidos.** A recuperação dos turnos anteriores de “Análise BGP LU” permitiu documentar as configurações, falhas e correções. A coleta posterior acrescentou os quatro running-configs reais, os startup-configs de R1/R2 e as verificações de persistência dos XRs.

**A Option C clássica com BGP-LU entre domínios independentes não foi validada.** O resultado funcional utiliza MP-eBGP VPNv4 direto entre R1/R2 sobre o transporte compartilhado IS-IS, LDP e SR-MPLS/SRMS.

As saídas históricas são CLI enviada pelo usuário no chat. Os backups são uma coleta posterior do estado combinado, com configurações de labs anteriores coexistindo. Uma sugestão do assistente só é tratada como configuração confirmada quando há CLI ou snapshot correspondente. Não houve alteração de roteamento, write memory, commit, reload ou novos pings durante esta coleta; apenas ajustes de paginação/largura do terminal e comandos de leitura.

## Topologia e papéis

```text
AS65101                    AS65000                         AS65102
R1 -------- XR1 ====================== XR2 -------- R2
3.3.3.3     1.1.1.1                   2.2.2.2       4.4.4.4
    10.0.13.0/30     10.0.12.0/30         10.0.24.0/30
                    10.0.12.4/30
```

| Enlace | Lado esquerdo | Lado direito |
| --- | --- | --- |
| R1–XR1 | R1 Fa0/0 10.0.13.1/30 | XR1 Gi0/0/0/1 10.0.13.2/30 |
| XR1–XR2 principal | XR1 Gi0/0/0/0 10.0.12.1/30 | XR2 Gi0/0/0/0 10.0.12.2/30 |
| XR1–XR2 alternativo | XR1 Gi0/0/0/2 10.0.12.5/30 | XR2 Gi0/0/0/2 10.0.12.6/30 |
| XR2–R2 | XR2 Gi0/0/0/1 10.0.24.1/30 | R2 Fa0/0 10.0.24.2/30 |
| VLAN 124 da Option A | R1 Fa0/0.124 10.124.0.1/30 | XR1 Gi0/0/0/1.124 10.124.0.2/30 |

R1/R2 usam IOS 15.2; os snapshots de XR1/XR2 identificam IOS XR 6.3.1. O transporte usa IS-IS CORE nível 2. Os enlaces entre XRs têm métricas 10 e 100. Há LDP nos enlaces de borda e SR-MPLS entre os XRs. O XR1 anuncia pelo mapping-server os mapeamentos 3.3.3.3/32 → índice 3 e 4.4.4.4/32 → índice 4.

**XR1–XR2 é iBGP no AS65000.** A fronteira estudada nas Options A/B é R1–XR1; o endpoint remoto é o XR2. R1 acumula as funções de PE e borda na B. Na C adaptada, os PEs são R1/R2 e as loopbacks nas VRFs simulam os endpoints de serviço. Não há CEs separados neste cenário.

| VRF / equipamento | RD | RT import/export | Endpoint |
| --- | --- | --- | --- |
| INTER-AS-LAB / R1 | 65101:124 | 65000:124 | Lo124 192.0.2.1/32 |
| INTER-AS-LAB / XR1 | 65000:124 | 65000:124 | Lo124 192.0.2.2/32 |
| INTER-AS-LAB / XR2 | 65000:125 | 65000:124 | Lo124 192.0.2.3/32 |
| INTER-AS-LAB / R2, tentativa posterior da C | 65102:124 | 65000:124 | Lo124 192.0.2.4/32 |
| OPTION-C / R1 | 65101:300 | 65000:300 | Lo300 192.0.2.11/32 |
| OPTION-C / R2 | 65102:300 | 65000:300 | Lo300 192.0.2.22/32 |

RD distingue o prefixo VPNv4; RT controla importação/exportação. Valores de RT coincidentes não garantem transporte funcional.

## Comparação para revisão

| Opção | Troca entre domínios | Aplicação neste lab |
| --- | --- | --- |
| A | IPv4/eBGP por VRF; cada borda trata a outra como CE | VLAN124 R1–XR1; transporte VPNv4 interno até XR2 |
| B | VPNv4 com labels entre ASBRs | R1–XR1 no enlace global; XR1 usa next-hop-self VPNv4 para XR2 |
| C clássica | VPNv4 multihop entre PEs/RRs; transporte rotulado para os PEs entre ASes | Não concluída com BGP-LU neste experimento |
| C adaptada | VPNv4 direto entre R1/R2 | Transporte compartilhado IS-IS/LDP/SR/SRMS validado pelos testes |

Referência conceitual: [RFC 4364, seção 10](https://www.rfc-editor.org/rfc/rfc4364.html#section-10). Três labels podem ser necessários na C quando o núcleo não conhece as /32 remotas, mas não são requisito universal. A/B e serviços antigos permanecem configurados; o lab não demonstrou a retirada de todas as rotas VPNv4 dos roteadores intermediários nem a separação dos IGPs dos provedores.

## Option A — VRF-to-VRF com eBGP

A VLAN124 foi acrescentada ao enlace físico R1–XR1, mantendo o transporte global sem tag. Trechos confirmados nos backups:

```text
! R1
ip vrf INTER-AS-LAB
 rd 65101:124
 route-target export 65000:124
 route-target import 65000:124
interface FastEthernet0/0.124
 encapsulation dot1Q 124
 ip vrf forwarding INTER-AS-LAB
 ip address 10.124.0.1 255.255.255.252
interface Loopback124
 ip vrf forwarding INTER-AS-LAB
 ip address 192.0.2.1 255.255.255.255
router bgp 65101
 address-family ipv4 vrf INTER-AS-LAB
  network 192.0.2.1 mask 255.255.255.255
  neighbor 10.124.0.2 remote-as 65000
  neighbor 10.124.0.2 activate
 exit-address-family
```

```text
! XR1: trechos da hierarquia ativa
vrf INTER-AS-LAB
 address-family ipv4 unicast
  import route-target
   65000:124
  export route-target
   65000:124
interface GigabitEthernet0/0/0/1.124
 vrf INTER-AS-LAB
 ipv4 address 10.124.0.2 255.255.255.252
 encapsulation dot1q 124
interface Loopback124
 vrf INTER-AS-LAB
 ipv4 address 192.0.2.2 255.255.255.255
router bgp 65000
 vrf INTER-AS-LAB
  rd 65000:124
  address-family ipv4 unicast
   redistribute connected
  neighbor 10.124.0.1
   remote-as 65101
   address-family ipv4 unicast
    route-policy PASS-ALL in
    route-policy PASS-ALL out
```

No XR2: VRF com o mesmo RT65000:124, RD65000:125, Loopback124 192.0.2.3/32, `redistribute connected` e `label mode per-vrf`. A sessão VPNv4 interna usa as loopbacks1.1.1.1/2.2.2.2.

### Falha de configuração no XR2

Às01:50, o commit foi bloqueado por inconsistência entre running e persistent. `show configuration failed` não trouxe configuração falha; `show configuration inconsistency` não foi aceito nessa CLI. Os comandos úteis foram `show configuration persistent diff`, `show configuration history alarm` e `show configuration commit list`.

O diff mostrava PASS-ALL e quatro policies de labs anteriores. O alarme tinha sido levantado às01:14:32. A conversa propôs `clear configuration inconsistency`; o eco da execução não foi recuperado, mas a coleta atual confirma o alarme limpo às01:53:00.

Às01:56:22, `show running-config route-policy PASS-ALL` retornou `% No such configuration item(s)`, embora o BGP Established continuasse referenciando essa policy. Foi proposta a restauração:

```text
route-policy PASS-ALL
 pass
end-policy
```

Também foram sugeridos `clear bgp vpnv4 unicast 1.1.1.1 soft in` e `clear bgp ipv4 labeled-unicast 1.1.1.1 soft in`. Não há eco auditado desses refreshes. Às01:57:20, o XR2 passou a mostrar os prefixos10.124.0.0/30,192.0.2.1/32 e192.0.2.2/32 na VPNv4/VRF. O backup atual confirma PASS-ALL presente. As quatro outras policies continuam ausentes e são tratadas na seção de ressalvas.

### Origem do ping precisa pertencer à VRF

Às01:58:32 o XR2 já tinha as rotas, mas ainda não tinha uma interface local na INTER-AS-LAB. `source 2.2.2.2` e `source lo0` retornaram `%% Invalid source address`: Lo0 pertence à tabela global. Após criar Lo124192.0.2.3/32 na VRF:

- XR2 .3→R1 .1: **5/5, RTT9/11/19ms**,01:59:50.
- XR2 .3→XR1 .2: **5/5, RTT1/2/9ms**,01:59:51.

O CEF do XR2 para .1 impunha `{ImplNull 24016}` via1.1.1.1. O CEF do XR1 às02:00:34 saía pela subinterface124 para10.124.0.1 com `{None}`, consistente com handoff IP da Option A. Uma consulta filtrada vazia de label24016 não foi usada como prova de ausência da entrada. Os dois testes acima são os pings A diretamente recuperados; não se inventa o RTT do teste reverso.

## Option B — MP-eBGP VPNv4 entre bordas

A sessão global R1 10.0.13.1/AS65101 ↔ XR1 10.0.13.2/AS65000 recebeu VPNv4. No R1, `neighbor 10.0.13.2 activate` e `send-community extended` ficam em `address-family vpnv4`. No XR1, o vizinho10.0.13.1 tem `address-family vpnv4 unicast` com PASS-ALL in/out. O LDP R1–XR1 estava Oper; o snapshot atual do R1 contém `mpls ip` e `mpls bgp forwarding` na Fa0/0.

Uma tentativa colou dois comandos `neighbor` na mesma linha e foi rejeitada. Isso foi erro de entrada, sem demonstrar falta de suporte VPNv4. A configuração da Option A não foi removida.

### Primeiro problema: next-hop errado no XR2

Às02:11:23, o CEF da VRF no XR2 para192.0.2.1/32 recursava em10.0.13.1/32, unresolved, com label23 e descarte. Pings falharam nos dois sentidos e traceroute mostrou asteriscos. Às02:13:56 o XR1 ainda anunciava o next-hop10.0.13.1.

`next-hop-self` estava apenas na AF IPv4; precisou ser aplicado na AF que transporta o serviço. Hierarquia confirmada no backup:

```text
router bgp 65000
 neighbor 2.2.2.2
  address-family vpnv4 unicast
   next-hop-self
```

Depois, o XR2 passou a usar1.1.1.1 e `{ImplNull 24018}`. Mesmo assim houve **0/10 às02:19**, portanto a resolução no ingresso não encerrava o diagnóstico.

### Segundo problema: recursão no próprio XR1

Às02:21:42 o XR1 ainda tinha recursão unresolved para10.0.13.1/32 com label23. O ping global XR2→XR1 já era5/5,1/1/1ms, e não havia erros nas interfaces examinadas. A correção específica deste cenário foi:

```text
router static
 address-family ipv4 unicast
  10.0.13.1/32 GigabitEthernet0/0/0/1
```

A rota está no running-config coletado. Não se generaliza essa solução como obrigatória para qualquer peering Ethernet ou qualquer versão do XR.

Depois da correção:

- XR2 .3→R1 .1: **5/5,9/9/9ms**,02:23:10.
- R1 .1→XR2 .3: **5/5,52/55/60ms**.
- R1 label23 para .1 na INTER-AS-LAB:1000bytes.
- XR1 às02:24:32:24018→23 para RD65101:124:.1,32240bytes;24019 Pop para10.0.13.1/32,37510bytes;24017→24011 para RD65000:125:.3,130076bytes.

As rotas/labels escolhidos sustentam o encaminhamento da B apesar da coexistência da A. Os contadores são snapshots, sem isolamento de cada fluxo ou captura de pacotes.

## Option C adaptada — separando serviço e transporte

### Tentativa de BGP-LU

A AF labeled-unicast XR1–R1 começou em `(NoNeg)` e passou a negociar após `send-label`. Ainda assim, o XR1 não recebeu a loopback esperada via LU. Ao anunciar `network 3.3.3.3 mask 255.255.255.255`, o R1 mostrou o prefixo BGP local, porém com `nolabel/nolabel`; o XR1 o aprendia por IPv4 unicast, enquanto a listagem de rotas do vizinho LU estava vazia.

Também foi testado `send-label explicit-null`; o detalhe do vizinho reconhecia explicit-null, mas o prefixo continuou sem label. O estado final retém `send-label` comum. O anúncio203.0.113.24/32 com label3 do LAB23 entre XRs não comprova transporte LU para3.3.3.3/32. Não há base para declarar uma limitação universal da imagem IOS nem uma causa raiz definitiva da tentativa LU.

### Sessão VPNv4 direta e VRF dedicada

R1↔R2 usa eBGP multihop entre3.3.3.3/4.4.4.4, update-sourceLoopback0 e `ebgp-multihop 10`. Os peers são desativados em IPv4 unicast e ativados em VPNv4 com extended communities. Trecho confirmado do R1:

```text
router bgp 65101
 neighbor 4.4.4.4 remote-as 65102
 neighbor 4.4.4.4 ebgp-multihop 10
 neighbor 4.4.4.4 update-source Loopback0
 address-family ipv4
  no neighbor 4.4.4.4 activate
 exit-address-family
 address-family vpnv4
  neighbor 4.4.4.4 activate
  neighbor 4.4.4.4 send-community extended
 exit-address-family
 address-family ipv4 vrf OPTION-C
  network 192.0.2.11 mask 255.255.255.255
 exit-address-family
```

O R2 usa o inverso: vizinho3.3.3.3, remote-as65101, network192.0.2.22/32 na OPTION-C. Os RDs são65101:300/65102:300 e o RT65000:300.

A primeira tentativa reutilizou INTER-AS-LAB (.1↔.4), coexistindo com as rotas A/B; os pings falharam. A VRF OPTION-C isolou o serviço, mas não resolveu sozinha o transporte: o R2 tinha .11 via3.3.3.3 e ainda falhava0/5. R1/R2 já alcançavam as loopbacks globais:5/5 em ambos os sentidos, RTT52/58/64ms e52/53/56ms. Ping IP global não comprova entrega de pacote com a pilha VPN.

O CEF de serviço do R2 impunha24008 e25; no R1 o label25 para192.0.2.11/32 na OPTION-C tinha0bytes antes da recuperação. No teste inicial .4, o contador do label22 no R2 permaneceu500bytes enquanto o ping reverso falhava; não foi tratado como delta de sucesso.

### Correção decisiva: voltar à resolução IS-IS/SRMS

Às02:43:12 a LFIB do XR1 mostrava16003 `Unlabelled`. Às02:49:09, `show cef 3.3.3.3/32 detail` mostrava `bgp-ext`, via10.0.13.1, context-label16003 e `{ImplNull None}`. A proposta corretiva foi retirar a originação BGP experimental da loopback do R1:

```text
configure terminal
router bgp 65101
 no network 3.3.3.3 mask 255.255.255.255
end
```

O eco da aplicação não está disponível, mas **o backup final confirma a ausência desse network**. A sequência imediatamente posterior confirma o resultado:

```text
RP/0/0/CPU0:XR1#show route 3.3.3.3/32
Tue Dec  1 02:49:44.123 UTC
Routing entry for 3.3.3.3/32
  Known via "isis CORE", distance 115, metric 10, labeled SR(SRMS), type level-2
  Installed Dec  1 02:49:36.693 for 00:00:07
  Routing Descriptor Blocks
    10.0.13.1, from 3.3.3.3, via GigabitEthernet0/0/0/1
      Route metric is 10
  No advertising protos.
```

Às02:49:44.813,16003 era Pop viaGi0/0/0/1→10.0.13.1,101bytes;24006 também era Pop para3.3.3.3/32. Os pings finais da OPTION-C passaram nos dois sentidos.

É um caso de interação entre seleção de rota e programação de labels nesta topologia, não uma regra de que BGP quebra SRMS. Sem captura no enlace, não se afirma o ponto exato de descarte de cada pacote.

### Pilha reconstruída a partir de CEF/LFIB

```text
R2  -- [24008,25] --> XR2
XR2 -- [16003,25] --> XR1
XR1 -- [25] -------> R1
R1  -- termina 25 -> VRF OPTION-C
```

Isso representa as entradas de encaminhamento observadas, não uma captura.24008 é o label de transporte recebido pelo XR2 para o caminho até 3.3.3.3/32; o XR2 troca para16003 e o XR1 faz Pop do transporte, preservando o VPN25 para o R1. Labels têm significado local e podem mudar;24008 no XR1 não precisa significar a mesma coisa que24008 no XR2. `ImplNull` descreve PHP, não um label3 transmitido no pacote. `Unlabelled` deve ser interpretado junto da recursão e da pilha, sem confundi-lo automaticamente com Pop seguro de apenas um label.

## Testes históricos consolidados

| Fase / sentido | Origem → destino | Resultado | RTT mín/méd/máx |
| --- | --- | --- | --- |
| A: XR2→R1 |192.0.2.3→192.0.2.1 |5/5 |9/11/19ms |
| A: XR2→XR1 |192.0.2.3→192.0.2.2 |5/5 |1/2/9ms |
| B: XR2→R1 |192.0.2.3→192.0.2.1 |5/5 |9/9/9ms |
| B: R1→XR2 |192.0.2.1→192.0.2.3 |5/5 |52/55/60ms |
| C: R2→R1 |192.0.2.22→192.0.2.11 |5/5 |40/51/56ms |
| C: R1→R2 |192.0.2.11→192.0.2.22 |5/5 |48/55/60ms |

```text
R2#ping vrf OPTION-C 192.0.2.11 source 192.0.2.22
Sending 5, 100-byte ICMP Echos to 192.0.2.11, timeout is 2 seconds:
Packet sent with a source address of 192.0.2.22
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 40/51/56 ms

R1#ping vrf OPTION-C 192.0.2.22 source 192.0.2.11
Sending 5, 100-byte ICMP Echos to 192.0.2.22, timeout is 2 seconds:
Packet sent with a source address of 192.0.2.11
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 48/55/60 ms
```

Não houve validação de convergência, failover, throughput, MTU máxima com DF, isolamento entre VRFs ou sobrevivência a reboot. Um teste de100bytes não comprova MTU para toda a pilha MPLS.

## Configurações coletadas e persistência

Coleta em01/12/2026 por volta de00:05–00:06 America/Sao_Paulo; os XRs registram03:06UTC. Os quatro arquivos passaram pela conferência de hostname e `end` final. São snapshots completos do running recebido, com estado de outros labs preservado. O manifesto registra origem e SHA256; os arquivos publicados têm lista própria de hashes. Algumas respostas iniciais da tabela VPNv4 foram cortadas pelo detector de prompt do coletor. Os originais foram mantidos como evidência parcial e as quatro tabelas foram coletadas novamente, com detecção exata do hostname, nos arquivos `*-vpnv4-supplement.txt` com horário próprio. Os snapshots de configuração estavam completos e não foram afetados.

| Caixa | Confirmação no running | Persistência observada |
| --- | --- | --- |
| R1 | A/B e OPTION-C; peer4.4.4.4; sem network3.3.3.3 | Startup antiga, sem as VRFs LAB24 e sem peer VPNv4 direto |
| R2 | INTER-AS-LAB e OPTION-C; peer3.3.3.3 | Startup antiga, sem as VRFs LAB24 e sem peer VPNv4 direto |
| XR1 | next-hop-self VPNv4; estática10.0.13.1/32 | persistent diff vazio; sem registros de alarme |
| XR2 | INTER-AS-LAB e PASS-ALL | persistent diff vazio; alarme limpo às01:53UTC |

**Backup do running não equivale a salvar startup.** Não foi executado write memory; não se afirma que R1/R2 preservariam o LAB24 após reload. Um diff persistente vazio no XR2 não significa que as policies antigas estejam corretas ou restauradas.

### Ressalva: quatro policies antigas ausentes no XR2

O running atual define PASS-ALL, mas ainda referencia:

| Policy ausente | Onde é referenciada | Comportamento descrito no diff histórico |
| --- | --- | --- |
| LAB21-RTBH-IN | neighbor1.1.1.1 IPv4 unicast in | community65000:666 → next-hop discard; demais pass |
| LAB22-DROP-OUT | neighbor1.1.1.1 IPv4 flowspec out | drop |
| EBGP-R2-ECMP-IN | neighbor10.0.24.2 IPv4 unicast in |198.51.100.0/24 → local-pref200; pass |
| LAB21-R2-OUT | neighbor10.0.24.2 IPv4 unicast out |198.51.100.77/32 → drop; demais pass |

São evidências de divergência do estado do equipamento em relação aos labs anteriores, não comandos restaurados. As páginas e backups antigos foram preservados. Nenhuma policy foi recriada automaticamente e não foi declarado que os labs anteriores continuam operacionais.

## Ordem de troubleshooting e comandos

1. Interfaces, IS-IS e alcance às loopbacks de transporte.
2. LDP/SR/LFIB para essas loopbacks.
3. AF BGP correta, policies existentes, prefixos recebidos/anunciados.
4. RD/RT, rota na VRF e origem do ping pertencente à VRF.
5. Recursão do next-hop em cada caixa, incluindo a borda de saída.
6. Label VPN + label de transporte, LFIB downstream e teste bidirecional.
7. Persistência em startup/commit, separada do sucesso do tráfego.

Os arquivos de evidências contêm os comandos realmente executados na coleta e suas respostas. A lista abaixo é roteiro de revisão, sem afirmar que todos foram repetidos agora:

```text
! IOS
show ip bgp vpnv4 all summary
show ip bgp vpnv4 all
show ip route vrf OPTION-C
show ip cef vrf OPTION-C 192.0.2.11 detail
show mpls forwarding-table
show startup-config
! IOS XR
show bgp vpnv4 unicast summary
show bgp ipv4 labeled-unicast summary
show bgp vpnv4 unicast
show route vrf INTER-AS-LAB
show cef vrf INTER-AS-LAB 192.0.2.1/32 detail
show route 3.3.3.3/32
show mpls forwarding
show configuration persistent diff
show configuration history alarm
```

## Revisão ativa

1. **Established basta?** Não: AF negociada, aceitação da rota, recursão, label e tráfego são verificações diferentes.
2. **Por que o primeiro next-hop-self não resolveu?** Estava na AF IPv4, enquanto a rota de serviço era VPNv4; depois ainda havia recursão defeituosa no XR1.
3. **Por que o ping com2.2.2.2 falhou na VRF?** A origem pertencia à tabela global.
4. **Por que criar OPTION-C não resolveu imediatamente?** Separou o serviço A/B, mas o defeito de transporte persistia.
5. **Por que C adaptada?** VPNv4 direto entre PEs, mas transporte por IGP compartilhado/LDP/SRMS; LU inter-AS completo não foi demonstrado.
6. **O que mudou no XR1 após remover o anúncio da loopback?**3.3.3.3/32 voltou a IS-IS/SRMS e16003 a Pop; os pings passaram.
7. **As configurações estão salvas para reload?** Backups existem, mas startup R1/R2 diverge. XRs têm diff persistente vazio; não houve reboot.

## Fontes, anexos e preservação

- [Conversa Análise BGP LU](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b): histórico de CLI, testes e orientações; orientações sem confirmação permanecem identificadas.
- [GitHub — guia completo e anexos](https://github.com/CaioKrauss/CCNP-CCIE-Labs/tree/main/02-MPLS-TE/LAB24-INTER-AS-MPLS-L3VPN).
- [Quatro running-configs e dois startup-configs](https://github.com/CaioKrauss/CCNP-CCIE-Labs/tree/main/02-MPLS-TE/LAB24-INTER-AS-MPLS-L3VPN/configs).
- [CLI atual, persistência, diferenças e manifesto](https://github.com/CaioKrauss/CCNP-CCIE-Labs/tree/main/02-MPLS-TE/LAB24-INTER-AS-MPLS-L3VPN/evidence).
- [Trechos históricos de CLI](https://github.com/CaioKrauss/CCNP-CCIE-Labs/blob/main/02-MPLS-TE/LAB24-INTER-AS-MPLS-L3VPN/HISTORICAL-EVIDENCE.md).
- [RFC4364, seção10](https://www.rfc-editor.org/rfc/rfc4364.html#section-10), referência conceitual.

A primeira versão da nota só tinha os cinco turnos finais. Esta revisão substitui aquela limitação pelo histórico recuperado e pela coleta real das caixas. Não existem snapshots completos independentes de cada fase A/B; os backups são do estado final combinado. As páginas e arquivos de laboratórios anteriores não foram sobrescritos.
