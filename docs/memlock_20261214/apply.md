# 잡 memlock 무제한 — PropagateResourceLimitsExcept=MEMLOCK (2026-12-14)

**계기** pykoocae-53 이 전한 운영 보고(12-14) — 대표 낙하 덱(약 480만 요소) 다중 노드: 2 노드 −17%, 4 노드 ≈ 1 노드, 8 노드 +58%,
16·64 노드는 TCP 포트 고갈·RDMA 없음으로 실행 실패. 8·16·64 노드에는 ① UCX LS-DYNA 컨테이너 ② memlock 무제한 ③ 실행기 pmix 가 모두 필요.
이 문서는 ② 의 KooSlurm(설치 자동화) 몫. ① 은 serviceApptainers, ③ 은 pyKooCAE(KooChainRun `environment.srun_mpi`).

## 원인

slurmd·slurmctld 유닛은 이미 `LimitMEMLOCK=infinity` 다(phase3·phase10). 그런데 slurm.conf 가 `PropagateResourceLimits=ALL` 이라
잡 프로세스의 한도는 **제출한 프로세스**의 것을 물려받는다. dev 실측: 대시보드 백엔드 서비스 `LimitMEMLOCK=65536`(64KB), 사용자 셸 `ulimit -l` = 64.
그래서 노드 설정과 무관하게 잡의 memlock 이 64KB 로 묶인다.

## 고침

`cluster/config/slurm_template.conf` — `PropagateResourceLimits=ALL` → `PropagateResourceLimitsExcept=MEMLOCK,NOFILE`.
NOFILE(열린 파일 수)도 같은 까닭이다 — dev 대시보드 백엔드 `LimitNOFILESoft=1024`, slurmd 131072. 다중 노드 MPI(btl tcp)는 랭크마다
다른 랭크 수만큼 소켓을 열어 1024 에 걸리면 EMFILE(Too many open files)이 난다(16·64 노드 실패 원인 후보, 운영 오류 원문으로 확인할 것).
다른 한도는 지금처럼 넘기고 memlock 만 slurmd 의 무제한을 받는다(Slurm FAQ #memlock, 둘은 함께 쓸 수 없다).
phase3 가 이 템플릿으로 slurm.conf 를 만들므로 새로 설치하는 클러스터는 이것으로 된다.

`cluster/setup/phase10_compute_deploy.sh` — 계산 노드에 `/etc/security/limits.d/90-smarttwin-memlock.conf`(soft·hard memlock unlimited).
KooChainRun 의 다중 노드 길은 둘이다(pykoocae-53, 12-14): (가) `mpi_launcher="srun"` → `srun --mpi=pmi2|pmix apptainer exec …` 는
slurmstepd 가 띄워 위의 slurmd 한도를 받는다. (나) 기본 `mpi_launcher="mpirun"` → 배치 스크립트의 호스트 `mpirun -hostfile …` 은
호스트 OpenMPI 의 plm 이 Slurm 을 모르면 원격 orted 를 **ssh** 로 띄우고, 그 랭크는 PAM(limits.d) 한도를 받는다. 운영의
「2 노드는 손으로 띄울 때만」도 mpirun + ssh 일 수 있다. 그래서 두 곳 모두 무제한이어야 한다.

## 이미 깔린 클러스터에 적용(운영자)

```bash
# 1) 컨트롤러(들)의 slurm.conf — 다중 헤드면 각 컨트롤러에서
CONF=$(scontrol show config | awk -F'= ' '/^SLURM_CONF/{print $2}')     # 예: /usr/local/slurm/etc/slurm.conf
sudo cp "$CONF" "$CONF.bak_$(date +%m%d)"
sudo sed -i -E 's/^PropagateResourceLimits(Except)?=.*/PropagateResourceLimitsExcept=MEMLOCK,NOFILE/' "$CONF"
grep -q '^PropagateResourceLimitsExcept=' "$CONF" || echo 'PropagateResourceLimitsExcept=MEMLOCK,NOFILE' | sudo tee -a "$CONF"
grep -n '^PropagateResourceLimits' "$CONF"                                # → PropagateResourceLimitsExcept=MEMLOCK,NOFILE 한 줄만

# 2) 모든 계산 노드에 같은 slurm.conf + slurmd 재시작(도는 잡은 죽지 않는다)
sudo ./cluster/scripts/fix_slurm_config_all_nodes.sh --config my_multihead_cluster_346.yaml

# 3) 컨트롤러 반영
sudo scontrol reconfigure
scontrol show config | grep -i '^PropagateResourceLimits'              # → PropagateResourceLimitsExcept = MEMLOCK,NOFILE
```

계산 노드 limits.d(이미 깔린 클러스터, 헤드에서 — 노드는 NOPASSWD sudo):

```bash
python3 -I -c "import yaml;[print(n['hostname']) for n in yaml.safe_load(open('my_multihead_cluster_346.yaml'))['nodes']['compute_nodes']]" > /tmp/compute_nodes.txt
while read -r n; do
  ssh -n -o BatchMode=yes -o ConnectTimeout=10 "$n" \
    "printf '* soft memlock unlimited\n* hard memlock unlimited\n' | sudo tee /etc/security/limits.d/90-smarttwin-memlock.conf >/dev/null" \
    || echo "FAIL $n"
done < /tmp/compute_nodes.txt
```

새 ssh 세션부터 적용된다(sshd `UsePAM yes`, Ubuntu 기본). 이미 떠 있는 세션·데몬은 그대로다.

## 확인

```bash
srun -N1 -n1 bash -c 'ulimit -l; ulimit -n'                               # (가) srun 길 → unlimited · 131072 (고치기 전에는 64 · 제출 쪽 값)
ssh -n <계산 노드> 'ulimit -l'                                              # (나) ssh 길 → unlimited
```

대시보드로 제출한 잡도 같다 — 잡 스크립트에 `ulimit -l` 한 줄을 넣어 로그에서 `unlimited` 를 본다.
되돌리기는 1) 의 `.bak` 으로 되돌린 뒤 2)·3), limits.d 는 그 파일을 지운다.

## 하지 않은 것

- 헤드(제출 쪽) 한도는 건드리지 않았다 — MEMLOCK 을 전파에서 뺐으므로 잡은 제출 쪽 64KB 를 받지 않는다.
- 옛 설정 스크립트(`configure_slurm_from_yaml.py`, `complete_slurm_setup.py`, `configure_slurm_cgroup_v2*.sh`)는 지금 셋업 경로가 아니라 고치지 않았다 —
  이들은 Propagate 줄을 쓰지 않아 Slurm 기본값(ALL)이 된다.
