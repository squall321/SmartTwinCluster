# 잡 memlock 무제한 — PropagateResourceLimitsExcept=MEMLOCK (2026-12-14)

**계기** pykoocae-53 이 전한 운영 보고(12-14) — 대표 낙하 덱(약 480만 요소) 다중 노드: 2 노드 −17%, 4 노드 ≈ 1 노드, 8 노드 +58%,
16·64 노드는 TCP 포트 고갈·RDMA 없음으로 실행 실패. 8·16·64 노드에는 ① UCX LS-DYNA 컨테이너 ② memlock 무제한 ③ 실행기 pmix 가 모두 필요.
이 문서는 ② 의 KooSlurm(설치 자동화) 몫. ① 은 serviceApptainers, ③ 은 pyKooCAE(KooChainRun `environment.srun_mpi`).

## 원인

slurmd·slurmctld 유닛은 이미 `LimitMEMLOCK=infinity` 다(phase3·phase10). 그런데 slurm.conf 가 `PropagateResourceLimits=ALL` 이라
잡 프로세스의 한도는 **제출한 프로세스**의 것을 물려받는다. dev 실측: 대시보드 백엔드 서비스 `LimitMEMLOCK=65536`(64KB), 사용자 셸 `ulimit -l` = 64.
그래서 노드 설정과 무관하게 잡의 memlock 이 64KB 로 묶인다.

## 고침

`cluster/config/slurm_template.conf` — `PropagateResourceLimits=ALL` → `PropagateResourceLimitsExcept=MEMLOCK`.
다른 한도는 지금처럼 넘기고 memlock 만 slurmd 의 무제한을 받는다(Slurm FAQ #memlock, 둘은 함께 쓸 수 없다).
phase3 가 이 템플릿으로 slurm.conf 를 만들므로 새로 설치하는 클러스터는 이것으로 된다.

## 이미 깔린 클러스터에 적용(운영자)

```bash
# 1) 컨트롤러(들)의 slurm.conf — 다중 헤드면 각 컨트롤러에서
CONF=$(scontrol show config | awk -F'= ' '/^SLURM_CONF/{print $2}')     # 예: /usr/local/slurm/etc/slurm.conf
sudo cp "$CONF" "$CONF.bak_$(date +%m%d)"
sudo sed -i -E 's/^PropagateResourceLimits=.*/PropagateResourceLimitsExcept=MEMLOCK/' "$CONF"
grep -q '^PropagateResourceLimitsExcept=' "$CONF" || echo 'PropagateResourceLimitsExcept=MEMLOCK' | sudo tee -a "$CONF"
grep -n '^PropagateResourceLimits' "$CONF"                                # → PropagateResourceLimitsExcept=MEMLOCK 한 줄만

# 2) 모든 계산 노드에 같은 slurm.conf + slurmd 재시작(도는 잡은 죽지 않는다)
sudo ./cluster/scripts/fix_slurm_config_all_nodes.sh --config my_multihead_cluster_346.yaml

# 3) 컨트롤러 반영
sudo scontrol reconfigure
scontrol show config | grep -i '^PropagateResourceLimits'              # → PropagateResourceLimitsExcept = MEMLOCK
```

## 확인

```bash
srun -N1 -n1 bash -c 'ulimit -l'                                          # → unlimited (고치기 전에는 64)
```

대시보드로 제출한 잡도 같다 — 잡 스크립트에 `ulimit -l` 한 줄을 넣어 로그에서 `unlimited` 를 본다.
되돌리기는 1) 의 `.bak` 으로 되돌린 뒤 2)·3).

## 하지 않은 것

- 계산 노드 `/etc/security/limits.d` 는 건드리지 않았다 — LS-DYNA 다중 노드는 srun(pmix/pmi2)으로 slurmstepd 가 띄우므로 slurmd 한도를 받는다.
  ssh 로 랭크를 띄우는 MPI 실행이 생기면 그때 limits.d 가 필요하다.
- 옛 설정 스크립트(`configure_slurm_from_yaml.py`, `complete_slurm_setup.py`, `configure_slurm_cgroup_v2*.sh`)는 지금 셋업 경로가 아니라 고치지 않았다 —
  이들은 Propagate 줄을 쓰지 않아 Slurm 기본값(ALL)이 된다.
