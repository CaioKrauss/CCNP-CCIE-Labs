# LAB 28 — BGP RPKI Route Origin Validation

**Resultado: origem AS65101 Valid no XR1; origem AS65102 Invalid no XR2; LAB28-RPKI-IN removeu o caminho inválido e preservou o caminho via XR1, com a sessão eBGP Established.** Este é o LAB28 RPKI/ROV. BGP PIC foi retirado da sequência proposta e não é republicado como LAB28.

## O que é e como funciona

ROV compara prefixo, comprimento máximo e AS de origem com registros autorizados. Não valida todo o AS-PATH. Neste lab foi usado um registro local estático, não um ROA publicado em uma RIR nem uma sessão RTR com validador externo. O modelo de validação de origem está descrito no [RFC 6811](https://www.rfc-editor.org/rfc/rfc6811.html).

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

## 1. Registro estático nos dois XR

```text
router bgp 65000
 rpki route 198.51.100.0/24 max 24 origin 65101
```

A linha foi colada pelo usuário no BGP completo do XR1 e no filtro `show running-config router bgp 65000 | include rpki` do XR2. O snapshot atual confirma ambos. Max 24 autoriza o /24 para AS65101; não autoriza o mesmo /24 originado por AS65102.

O [BGP completo histórico do XR1](configs/XR1-bgp-historical.txt) está preservado literalmente: router-id, RPKI, multipath-relax, additional-paths/LAB19-ADDPATH, network 203.0.113.24/32, LAB23-ALLOC, AFs IPv4/vpnv4/EVPN/FlowSpec, vizinhos 2.2.2.2 e 10.0.13.1 e VRFs SRTE-LAB/INTER-AS-LAB. **É o bloco router bgp completo colado, não o show running-config completo do equipamento.** As definições externas das policies não fazem parte daquele comando; o snapshot atual contém o contexto adicional.

## 2. Sequência real de diagnóstico

| Etapa histórica (04/12 UTC) | Evidência | Interpretação |
|---|---|---|
| 04:12–04:13 XR1 | `Origin-AS validity: valid`, `V*>`, AS65101 | Origem autorizada observada |
| 04:14 R2 | 198.51.100.0/24 local e anunciado a 10.0.24.1 | Originação do anúncio confirmada |
| 04:14:43 XR2 | Established, `eBGP neighbor with no inbound or outbound policy; defaults to 'drop'` | Ausência de policy bloqueava anúncios; não era ainda rejeição RPKI |
| 04:15:59 XR2 | AS65102 com `Origin-AS validity: not-found`, `N*>` | Registro local ainda não disponível no XR2 nessa etapa |
| 04:16:29 XR2 | `I*>` via 10.0.24.2, AS65102 | Invalid, mas ainda best; validar não equivale a rejeitar |
| 04:17:26 XR2 | 1 path, AS65101 via 1.1.1.1 | Caminho inválido removido após filtro |
| 04:17:27 XR2 | Established, LAB28-RPKI-IN, 0 accepted, By policy: 1 | Filtro aplicado sem derrubar o peering |

A palavra minúscula `valid` na descrição comum de um path BGP não equivale a RPKI Valid. Para RPKI, usar `Origin-AS validity` ou os códigos V/I/N. A saída final do XR2 preserva o AS65101 via XR1, mas não imprime explicitamente V nesse caminho iBGP; a comprovação explícita de Valid foi feita no XR1.

## 3. RPL de entrada no XR2

O corpo abaixo é um **recorte da configuração atual coletada**, consistente com a policy sugerida na conversa e com o nome aplicado no output histórico:

```text
route-policy LAB28-RPKI-IN
  if validation-state is invalid then
    drop
  else
    pass
  endif
end-policy
```

Aplicação no vizinho:

```text
router bgp 65000
 neighbor 10.0.24.2
  address-family ipv4 unicast
   route-policy LAB28-RPKI-IN in
```

Invalid é descartado; os demais estados passam pela lógica else. A preservação do caminho AS65101 e a rejeição do AS65102 foram observadas. Não houve teste separado de um prefixo NotFound após aplicar a policy; sua permissão é inferida da configuração, não um resultado de tráfego medido.

## 4. Resultado e limites

O último detail histórico do prefixo tem `Paths: (1 available, best #1)`, AS65101 e next-hop 1.1.1.1. O vizinho 10.0.24.2 permaneceu Established e a contagem por policy chegou a 1. O total cumulativo de dois prefixos negados incluía um evento anterior `No policy: 1`; não atribuir ambos ao RPKI.

Não foram testados validador externo/RTR, expiração/refresh, falha de cache, maxLength com anúncio mais específico ou BGPsec. Não houve medição do plano de dados para este /24. A coleta atual preserva o filtro e a entrada estática, mas fica separada das transições históricas.

## Comandos de revisão

```text
show running-config router bgp 65000
show running-config route-policy LAB28-RPKI-IN
show bgp origin-as validity
show bgp ipv4 unicast 198.51.100.0/24 detail
show bgp neighbors 10.0.24.2
show ip bgp 198.51.100.0
show ip bgp neighbors 10.0.24.1 advertised-routes
```

Os dois últimos são do R2 IOS. Primeiro confirmar anúncio e políticas eBGP, depois o registro local e o estado de origem, por fim a aceitação/rejeição. Uma sessão Established sozinha não comprova que o prefixo foi aceito.

## Fontes e arquivos

Fonte principal: [conversa Análise BGP LU](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b). Os IDs de mensagem em outputs permitem rastrear cada trecho; acesso à conversa depende da conta. Documentado em 06/12/2026.

- [CLI histórica integral deste lab](outputs/historical-cli.txt): somente mensagens coladas pelo usuário, sanitizadas.
- [Índice estruturado das mensagens](outputs/source-index.json).
- [Configurações e cobertura temporal](configs/README.md).
- [Quatro running-configs completos atuais e diagnósticos](../../09-Automation/snapshots/LAB27-29-2026-12-06/).
- [Roteiro reconstruído, não show run](RECONSTRUCAO.md).

Nenhuma resposta anterior do assistente foi tratada como saída coletada. Comandos sugeridos anteriormente só são chamados de aplicados quando há evidência CLI, configuração atual ou relato explícito, com a origem indicada.
