# Configuração mínima reconstruída — não é show run

Este roteiro reúne passos da conversa e configuração atual. O BGP completo histórico de XR1 está em configs/XR1-bgp-historical.txt; os quatro running completos atuais estão no snapshot compartilhado. Não tratar esta seleção como backup integral.

```text
! R1
ip route 198.51.100.0 255.255.255.0 Null0
router bgp 65101
 network 198.51.100.0 mask 255.255.255.0
 neighbor 10.0.13.2 remote-as 65000
! R2 — anúncio intencionalmente não autorizado pelo registro local
ip route 198.51.100.0 255.255.255.0 Null0
router bgp 65102
 network 198.51.100.0 mask 255.255.255.0
 neighbor 10.0.24.1 remote-as 65000
! XR1 e XR2, em cada equipamento
router bgp 65000
 rpki route 198.51.100.0/24 max 24 origin 65101
```

No XR2, policy inicial de passagem permitiu observar o anúncio antes do filtro:

```text
route-policy PASS-ALL
 pass
end-policy
router bgp 65000
 neighbor 10.0.24.2
  remote-as 65102
  address-family ipv4 unicast
   route-policy PASS-ALL in
   route-policy PASS-ALL out
```

Estado final do filtro, observado na configuração atual:

```text
route-policy LAB28-RPKI-IN
 if validation-state is invalid then
  drop
 else
  pass
 endif
end-policy
router bgp 65000
 neighbor 10.0.24.2
  address-family ipv4 unicast
   route-policy LAB28-RPKI-IN in
```

No XR, alterações exigem commit. A sessão iBGP entre 1.1.1.1 e 2.2.2.2, o IGP e as interfaces são pré-requisitos herdados, documentados nos backups, não criados por este recorte. Não remover as políticas de outros labs ao reproduzir.
