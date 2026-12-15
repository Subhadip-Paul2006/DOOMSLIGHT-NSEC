# Backend engine ownership

The documentation registry defines 24 ranks, including three later PS-04 ranks.
These are planning IDs, not 24 implemented modules or necessarily 24 standalone models.
Do not renumber them. Resolve missing specs before implementing affected ranks.
Front end is out of scope. Python owns each public rank entry point; a Rust component
may be added only when scoped and must remain behind its owning rank's interface.
Keep common contracts separate from engine behavior and route engines through a
shared orchestrator rather than calling another rank's internal implementation.

| Rank | Design location | Planned Python entry point | Implementation |
| --- | --- | --- | --- |
| 01 | [rank_01_worm_custody_social_lineage](../rank_01_worm_custody_social_lineage/readme.md) | `backend/python/src/ps05/engines/rank_01.py` | Not started |
| 02 | [rank_02_cdvf_hybrid_gnn_dual_engine](../rank_02_cdvf_hybrid_gnn_dual_engine/readme.md) | `backend/python/src/ps05/engines/rank_02.py` | Not started |
| 03 | [rank_03_aif_imlf_hybrid_localization](../rank_03_aif_imlf_hybrid_localization/readme.md) | `backend/python/src/ps05/engines/rank_03.py` | Not started |
| 04 | [rank_04_vista_cfitsa_cctv_bitstream](../rank_04_vista_cfitsa_cctv_bitstream/readme.md) | `backend/python/src/ps05/engines/rank_04.py` | Not started |
| 05 | [rank_05_auras_indian_audio_enf](../rank_05_auras_indian_audio_enf/readme.md) | `backend/python/src/ps05/engines/rank_05.py` | Not started |
| 06 | [rank_06_vista_avsc_rppg_coherence](../rank_06_vista_avsc_rppg_coherence/readme.md) | `backend/python/src/ps05/engines/rank_06.py` | Not started |
| 07 | [rank_07_cmms_container_provenance_graph](../rank_07_cmms_container_provenance_graph/readme.md) | `backend/python/src/ps05/engines/rank_07.py` | Not started |
| 08 | [rank_08_ontf_pcap_stream_bridge](../rank_08_ontf_pcap_stream_bridge/readme.md) | `backend/python/src/ps05/engines/rank_08.py` | Not started |
| 09 | [rank_09_cstv_clock_drift_allen_algebra](../rank_09_cstv_clock_drift_allen_algebra/readme.md) | `backend/python/src/ps05/engines/rank_09.py` | Not started |
| 10 | [rank_10_vista_cvi_integrity_gated_vision](../rank_10_vista_cvi_integrity_gated_vision/readme.md) | `backend/python/src/ps05/engines/rank_10.py` | Not started |
| 11 | [rank_11_c2pa_blind_provenance_recovery](../rank_11_c2pa_blind_provenance_recovery/readme.md) | `backend/python/src/ps05/engines/rank_11.py` | Not started |
| 12 | [rank_12_ufdr_xry_e01_container_bridge](../rank_12_ufdr_xry_e01_container_bridge/readme.md) | `backend/python/src/ps05/engines/rank_12.py` | Not started |
| 13 | [rank_13_aif_geo_solar_shadow_ephemeris](../rank_13_aif_geo_solar_shadow_ephemeris/readme.md) | `backend/python/src/ps05/engines/rank_13.py` | Not started |
| 14 | [rank_14_ufredf_archify_ir_workbench](../rank_14_ufredf_archify_ir_workbench/readme.md) | `backend/python/src/ps05/engines/rank_14.py` | Not started |
| 15 | [rank_15_airgap_signed_weight_registry](../rank_15_airgap_signed_weight_registry/readme.md) | `backend/python/src/ps05/engines/rank_15.py` | Not started |
| 16 | [rank_16_doc_medical_forgery_engine](../rank_16_doc_medical_forgery_engine/readme.md) | `backend/python/src/ps05/engines/rank_16.py` | Not started |
| 17 | [rank_17_two_stage_phash_pdq_triage](../rank_17_two_stage_phash_pdq_triage/readme.md) | `backend/python/src/ps05/engines/rank_17.py` | Not started |
| 18 | [rank_18_cdvf_bench_indian_adversarial](../rank_18_cdvf_bench_indian_adversarial/readme.md) | `backend/python/src/ps05/engines/rank_18.py` | Not started |
| 19 | [rank_19_cchdf_8carrier_steganalysis](../rank_19_cchdf_8carrier_steganalysis/readme.md) | `backend/python/src/ps05/engines/rank_19.py` | Not started |
| 20 | [rank_20_active_exhibit_watermarking](../rank_20_active_exhibit_watermarking/readme.md) | `backend/python/src/ps05/engines/rank_20.py` | Not started |
| 21 | [rank_21_psea_physical_side_channel](../rank_21_psea_physical_side_channel/readme.md) | `backend/python/src/ps05/engines/rank_21.py` | Not started |
| 22 | `rank_22_text_llm_forensics` (spec files missing from this snapshot) | `backend/python/src/ps05/engines/rank_22.py` | Not started |
| 23 | `rank_23_ooc_multimodal_claim_verifier` (spec files missing from this snapshot) | `backend/python/src/ps05/engines/rank_23.py` | Not started |
| 24 | `rank_24_misinfo_campaign_verdict_graph` (spec files missing from this snapshot) | `backend/python/src/ps05/engines/rank_24.py` | Not started |
