# Record of the trainings

Written by `amount.py record`. 18 of 30 trainings finished. What each step does is in [training-steps.md](../../../docs/training-steps.md).

| Messages | Seed | Toxic | Times each is read | Began | Minutes | Error, first 8 steps | Error, last 8 steps | Validation error before | Lowest | After step 128 | Toxic League messages before (AUC) | After | Fingerprint of the filter |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 125 | 0 | 14 | 65.5 | 2026-12-29 04:23 | 9.3 | 0.259 | 0.001 | 0.306 | 0.250 (step 16) | 0.358 | 0.864 | 0.884 | `029f50b95e76` |
| 125 | 1 | 14 | 65.5 | 2026-12-29 05:24 | 10.5 | 0.307 | 0.001 | 0.306 | 0.219 (step 16) | 0.310 | 0.864 | 0.893 | `62ad64e81fa4` |
| 125 | 2 | 14 | 65.5 | 2026-12-29 06:26 | 8.9 | 0.303 | 0.001 | 0.306 | 0.233 (step 16) | 0.345 | 0.864 | 0.872 | `de2b463dd48d` |
| 250 | 0 | 27 | 32.8 | 2026-12-29 04:54 | 9.6 | 0.252 | 0.002 | 0.306 | 0.243 (step 16) | 0.335 | 0.864 | 0.904 | `36b14452ca74` |
| 250 | 1 | 27 | 32.8 | 2026-12-29 05:55 | 10.0 | 0.283 | 0.001 | 0.306 | 0.225 (step 16) | 0.309 | 0.864 | 0.892 | `d07f90393330` |
| 250 | 2 | 27 | 32.8 | 2026-12-29 06:56 | 10.2 | 0.276 | 0.002 | 0.306 | 0.232 (step 32) | 0.347 | 0.864 | 0.891 | `6410ee87f718` |
| 500 | 0 | 54 | 16.4 | 2026-12-29 04:33 | 10.8 | 0.253 | 0.005 | 0.306 | 0.217 (step 32) | 0.280 | 0.864 | 0.911 | `e67baed1cc24` |
| 500 | 1 | 54 | 16.4 | 2026-12-29 05:35 | 9.7 | 0.237 | 0.003 | 0.306 | 0.213 (step 32) | 0.300 | 0.864 | 0.900 | `1bf95257238e` |
| 500 | 2 | 54 | 16.4 | 2026-12-29 06:36 | 10.1 | 0.301 | 0.011 | 0.306 | 0.200 (step 32) | 0.267 | 0.864 | 0.909 | `cb2ffd9d87d0` |
| 1,000 | 0 | 108 | 8.2 | 2026-12-29 05:04 | 10.2 | 0.261 | 0.021 | 0.306 | 0.194 (step 32) | 0.242 | 0.864 | 0.915 | `bffd471f5fc3` |
| 1,000 | 1 | 108 | 8.2 | 2026-12-29 06:05 | 10.4 | 0.249 | 0.035 | 0.306 | 0.194 (step 32) | 0.224 | 0.864 | 0.930 | `f2587207b06d` |
| 1,000 | 2 | 108 | 8.2 | 2026-12-29 07:07 | 9.9 | 0.288 | 0.040 | 0.306 | 0.195 (step 32) | 0.211 | 0.864 | 0.924 | `4e7989146ee4` |
| 2,000 | 0 | 217 | 4.1 | 2026-12-29 05:14 | 9.8 | 0.241 | 0.079 | 0.306 | 0.190 (step 32) | 0.198 | 0.864 | 0.927 | `a157c377afec` |
| 2,000 | 1 | 217 | 4.1 | 2026-12-29 06:16 | 10.2 | 0.300 | 0.101 | 0.306 | 0.186 (step 64) | 0.186 | 0.864 | 0.936 | `0b514d35a160` |
| 2,000 | 2 | 217 | 4.1 | 2026-12-29 07:17 | 9.8 | 0.252 | 0.090 | 0.306 | 0.188 (step 64) | 0.190 | 0.864 | 0.927 | `ad4c7c33ad0a` |
| 7,981 | 0 | 864 | 1.0 | 2026-12-29 04:44 | 9.9 | 0.286 | 0.143 | 0.306 | 0.176 (step 128) | 0.176 | 0.864 | 0.938 | `3539376d92ce` |
| 7,981 | 1 | 864 | 1.0 | 2026-12-29 05:45 | 10.0 | 0.300 | 0.135 | 0.306 | 0.173 (step 128) | 0.173 | 0.864 | 0.938 | `b39495d0f031` |
| 7,981 | 2 | 864 | 1.0 | 2026-12-29 06:46 | 9.8 | 0.270 | 0.210 | 0.306 | 0.173 (step 128) | 0.173 | 0.864 | 0.936 | `b516084eea78` |

Every step of each training, with the learning rate, the error and the numbers of the messages used, is in `<messages>_<seed>_steps.csv`, in this folder.

## Made with

```json
{
 "python": "3.11.9",
 "torch": "2.16.0+cpu",
 "transformers": "5.27.1",
 "numpy": "2.4.6",
 "pandas": "3.1.2",
 "processor_threads": 5,
 "code_sha256": {
  "amount.py": "f6a3264c714c473bcfb1cbc6118838b6b3592397f143447bed60cbd8cc182488",
  "retrain.py": "998fb20a410b6a32d5184bff130f1bb38031c9ef233d43877ce1851cb1d2a983",
  "analyse.py": "4869b8a2c260cc2ac9c38bdf0ec6f6c4508d4a5645a144ce69b709ccaceacf92"
 },
 "sha256": {
  "model.safetensors": "2c272885d24138df70bff1b3cd944a999bd6b41dad33209730aa8ba074f6ad09",
  "2_16000_chatlogs_english_only_test_split.csv": "502f40cbfa37f3cc5f30d8ee86415dc01e2987ee512af665fc239bf7a1aef615",
  "2_16000_chatlogs_english_only_train_split.csv": "be0b648f82fa17445813148c152ffb1d1140cf3ee11df9715c15a2938e017e2a"
 },
 "settings": {
  "steps": 128,
  "warm_up_steps": 13,
  "highest_learning_rate": 2e-05,
  "batch": 64,
  "weight_harmless": 1.15,
  "weight_toxic": 1.0,
  "optimiser": "AdamW, weight decay 0.01",
  "longest_message_in_tokens": 192
 }
}
```
