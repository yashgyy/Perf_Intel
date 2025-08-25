#Bandwidth
perf stat -e unc_m_cas_count.rd_reg,unc_m_cas_count.wr_wmm,unc_m_cas_count.all -o bandwidth_metrics.csv -x , ./workload
#Core Metrics
perf stat -e L1-icache-load-misses,icache_64b.iftag_hit,icache_64b.iftag_miss,L1-dcache-load-misses,L1-dcache-loads,l2_rqsts.miss,l2_rqsts.references,LLC-load-misses,LLC-loads,l2_rqsts.code_rd_miss,l2_rqsts.demand_data_rd_miss -o core_metrics.csv -x , ./workload