# Sprint 3 Comparative Evaluation

This report compares three features of PetCare AI: Retrieval-Augmented Generation (RAG), multi-agent coordination and partial fine-tuning of the ResNet-18 image classifier. The purpose is to evaluate response quality, task performance and execution time under comparable conditions.

The [Sprint 3 evaluation notebook](../../notebooks/Sprint_3_Evaluation.ipynb) contains the detailed evaluation procedures, results and visualizations. Only formal evaluation runs are included in this report. Smoke tests and diagnostic retries are excluded.

## 1. Without RAG vs. with RAG

### Methodology

The evaluation examines how document retrieval affects response quality, grounding and execution time. Five questions cover dog registration in Finland, buying a puppy online, cat vaccinations, pet care requirements in Finland and dog registration in Canada. The Canadian registration question tests how the assistant handles information that is not available in the knowledge base.

Each question was evaluated once with and without RAG in three configurations, resulting in 30 formal evaluation runs. Each run started with a fresh conversation state. Model settings remained the same within each paired comparison, and external resource searches were disabled in both modes.

With RAG enabled, the three highest-ranked document chunks were retrieved from the Chroma vector database using all-MiniLM-L6-v2 embeddings and supplied to the model. With RAG disabled, document retrieval was prevented. Further implementation details are available in the [RAG documentation](../RAG_DOCUMENTATION.md).

The hosted model was Qwen 3.8 27B through Groq, with low reasoning effort in both VS Code and Colab. The local model was Qwen3.5-4B in Colab, using 4-bit NF4 quantization with sampling disabled.

Responses were assessed based on correctness, relevance, completeness, grounding and handling of missing evidence. Each response received a Pass, Partial or Fail assessment. Retrieval relevance, execution status and elapsed time were also recorded. Average execution times include incomplete and failed attempts.

### Results

| Configuration | Without RAG (Pass / Partial / Fail) | With RAG (Pass / Partial / Fail) | Mean time without RAG | Mean time with RAG |
|---|---:|---:|---:|---:|
| Groq, VS Code | 0 / 4 / 1 | 3 / 2 / 0 | 24.26 s | 29.77 s |
| Groq, Colab | 0 / 4 / 1 | 2 / 1 / 2 | 13.83 s | 22.13 s |
| Local Qwen, Colab | 0 / 3 / 2 | 3 / 2 / 0 | 38.38 s | 26.62 s |
| **Total** | **0 / 11 / 4** | **8 / 5 / 2** | — | — |

### Key findings

RAG improved overall response quality. Eight responses received a Pass with RAG enabled, compared with none without RAG.

For RAG-01, which concerns dog registration in Finland, the Groq response in VS Code used information from the Finnish Food Authority when RAG was enabled. Without RAG, the response included claims about dog registration and dog tax that were not supported by the recorded source.

For RAG-05, the assistant recognized that the available documents covered Finnish regulations rather than Canadian registration requirements. The response acknowledged the lack of relevant evidence.

Document retrieval succeeded in all 15 RAG-enabled runs, although some retrieved chunks were irrelevant. Average execution time increased in both Groq configurations but decreased in the local Qwen configuration.

### Limitations

The evaluation used a small set of questions, manual assessments and one execution per question in each mode and configuration. The Groq evaluation in Colab included two API failures with RAG enabled due to reported rate limits and one truncated response without RAG. Execution times were also affected by the runtime environment and API conditions. Therefore, the results do not establish that RAG will always improve response quality or execution time.

**Supporting evidence:** [Groq VS Code results](../../evaluation/results/rag_groq_20261204T204414Z_4c1c7a6f52244cabb4dcde46f402744e.json), [Groq Colab results](../../evaluation/results/rag_groq_20261204T234759Z_67950aa18acc4b488ff26c8a9b2efa16.json), [Local Qwen results](../../evaluation/results/rag_qwen_20261205T003622Z_8ecfb69de06345ab82d1ca85b76d72f1.json), [response quality chart](../../evaluation/screenshots/rag/response_quality_chart.png), [execution time chart](../../evaluation/screenshots/rag/execution_time_chart.png).

## 2. Single-agent vs. multi-agent

### Methodology

The evaluation examines whether specialist delegation improves response quality, task completion and handling of missing information. Five questions cover breed information, pet health, budget calculations, a combined travel and budget request, and a budget request with incomplete information.

Both configurations used Groq-hosted Qwen 3.8 27B with medium reasoning effort in VS Code. Each question was evaluated once per configuration, resulting in ten formal runs. Each request started with a fresh conversation state, and a 65-second interval was maintained between requests.

The single-agent configuration used automatic RAG and MCP tools. The multi-agent configuration used the Concierge to delegate tasks through A2A to four specialists: Breed and Adoption, Health and Care, Pet Budget, and Travel and Regulations. A Reviewer was available for selected tasks. Further details are available in the [agent architecture documentation](../A2A_AND_DEEP_AGENTS.md).

Responses were assessed based on correctness, completeness and task success. Tool selection, specialist coordination, Reviewer activity, missing-input handling and execution time were also examined. Response quality was assessed separately from technical completion.

### Results

| Configuration | Pass | Partial | Fail | Final answer status | Mean execution time |
|---|---:|---:|---:|---:|---:|
| Single agent | 1 | 3 | 1 | 5 / 5 | 27.08 s |
| Multi-agent Concierge | 2 | 3 | 0 | 5 / 5 | 26.41 s |

### Key findings

The multi-agent configuration achieved two Pass results and no Fail results, while the single-agent configuration achieved one Pass and one Fail result.

For MA-05, only a monthly food cost of €60 was provided. The Pet Budget specialist identified the missing costs, and the Concierge requested the necessary information without calculating an unsupported total. The single-agent response ended before providing a usable answer. The multi-agent response received a Pass, while the single-agent response received a Fail.

For MA-04, both configurations correctly calculated ownership costs of €100 per month and €1,200 per year. The Concierge coordinated the Travel and Budget specialists and invoked the Reviewer. However, incomplete travel information resulted in a Partial assessment for both configurations.

Across the five requests, six specialist calls were completed successfully, covering all four specialist agents. The Reviewer was invoked twice. The multi-agent configuration was faster on the budget-related tasks but slower on the combined travel and budget request. The average execution times were similar.

### Limitations

The configurations used different prompts, retrieval mechanisms, token limits and retry settings. The comparison therefore measures the overall behavior of the two systems rather than the isolated effect of specialist delegation.

The small sample, manual assessments and single execution per configuration limit conclusions about reliability and speed. Health and travel information was assessed against the recorded evidence rather than independently verified. Successful specialist and Reviewer execution does not guarantee factual correctness.

**Supporting evidence:** [multi-agent evaluation results and coordination traces](../../evaluation/results/multi_agent_20261205T213606Z_5b1eaa500a5f458bbd760965cb6d841d.json), [response quality chart](../../evaluation/screenshots/multi_agent/response_quality_chart.png), [specialist coordination results](../../evaluation/screenshots/multi_agent/specialist_coordination.png).

## 3. Baseline vs. fine-tuned ResNet-18

### Methodology

The evaluation examines the effect of partial fine-tuning on pet breed classification accuracy and inference time. The baseline uses a pretrained ResNet-18 with a frozen backbone and a trained classification head. The fine-tuned model uses the same architecture with the final residual block and classification head fine-tuned.

The [baseline checkpoint](../../resources/vision/best_resnet18.pth) and [fine-tuned checkpoint](../../resources/vision/petcare_resnet18.pth) were evaluated once on the same official Oxford-IIIT Pet test dataset. The dataset contains 3,669 held-out images representing 37 breeds.

Both models used identical preprocessing, including resizing, center cropping and ImageNet normalization. The evaluation used a batch size of 32, evaluation mode and a Tesla T4 GPU in Google Colab. GPU warm-up was performed before measuring inference time. Further details are available in the [image classification documentation](../image_classification.md).

The evaluation measured Top-1 accuracy, Top-3 accuracy, average cross-entropy loss and average inference time per image. Top-1 accuracy measures whether the highest-ranked prediction is correct. Top-3 accuracy measures whether the correct breed appears among the three highest-ranked predictions.

### Results

| Metric | Baseline | Fine-tuned |
|---|---:|---:|
| Top-1 accuracy | 88.77% | 89.67% |
| Top-3 accuracy | 98.01% | 97.96% |
| Test loss | 0.3986 | 0.3910 |
| Mean inference time | 1.1974 ms/image | 1.1916 ms/image |

### Key findings

Fine-tuning improved Top-1 accuracy by 0.90 percentage points. The baseline correctly classified 3,257 images using the highest-ranked prediction, while the fine-tuned model correctly classified 3,290 images. This represents a net increase of 33 correct predictions.

Test loss decreased from 0.3986 to 0.3910, while Top-3 accuracy decreased slightly. Average inference time remained approximately 1.2 milliseconds per image for both models. The small timing difference does not establish a meaningful speed improvement.

### Limitations

The evaluation used one test dataset and one run per checkpoint. The baseline checkpoint did not contain explicit training-stage metadata. The saved results contain aggregate metrics rather than individual predictions, so specific images with changed predictions cannot be identified.

Inference time measures the classifier's forward pass and excludes preprocessing, YOLO object detection and other application operations. The results therefore do not represent the performance of the complete image-processing pipeline. This comparison covers ResNet-18 fine-tuning rather than Qwen fine-tuning.

**Supporting evidence:** [ResNet-18 evaluation results](../../evaluation/results/fine_tuning_resnet18_20261206T133611Z.json), [accuracy comparison chart](../../evaluation/screenshots/fine_tuning/accuracy_comparison.png), [inference time chart](../../evaluation/screenshots/fine_tuning/inference_time_comparison.png).

## 4. Changes after the experiments

Two application improvements were introduced after the comparative evaluations. The resource-search fix prevents duplicate species terms in search queries. The Concierge fix allows successful specialist results to be retained when another specialist is unavailable.

The comparative results are based on the original saved runs. The effect of these later changes on comparative performance was not measured.

## 5. Summary

The following table summarizes one concrete comparison example for each evaluated capability using the assignment's results template. The detailed sections above report results across all selected inputs.

| Comparison | Test input | Variant A result | Variant B result | Evidence / scores | Conclusion |
|---|---|---|---|---|---|
| RAG | RAG-01: Legal requirements for identifying and registering a dog in Finland (Groq, VS Code) | Without RAG: Included unsupported registration and dog-tax claims. | With RAG: Used the Finnish Food Authority registration source. | A: Fail; B: Pass. [RAG results](../../evaluation/results/rag_groq_20261204T204414Z_4c1c7a6f52244cabb4dcde46f402744e.json). | RAG provided better grounding for this question. |
| Agents | MA-05: Calculate monthly and annual dog ownership costs when only the monthly food cost of €60 is known. | Single agent: Ended before providing a usable answer. | Multi-agent: Requested missing cost information without inventing a total. | A: Fail; B: Pass. [Agent results and traces](../../evaluation/results/multi_agent_20261205T213606Z_5b1eaa500a5f458bbd760965cb6d841d.json). | Specialist delegation handled missing budget information more effectively in this case. |
| Fine-tuning | The same 3,669 held-out Oxford-IIIT Pet test images. | Baseline ResNet-18: 3,257 correct Top-1 predictions; 88.77% accuracy. | Fine-tuned ResNet-18: 3,290 correct Top-1 predictions; 89.67% accuracy. | Top-1 accuracy increased by 0.90 percentage points. [ResNet-18 results](../../evaluation/results/fine_tuning_resnet18_20261206T133611Z.json). | Fine-tuning produced a modest accuracy improvement with comparable inference time. |

RAG improved response quality and grounding, although irrelevant retrievals and API failures remained limitations. The multi-agent configuration demonstrated effective specialist coordination and better handling of missing budget information, with similar average execution time to the single-agent configuration. Partial fine-tuning of ResNet-18 produced a modest improvement in Top-1 accuracy and test loss, while maintaining comparable inference performance.

Overall, the three evaluations demonstrate the practical contribution of the new capabilities to PetCare AI. The results also highlight the importance of relevant retrieval, reliable specialist coordination and consistent evaluation conditions. The limited number of runs and the identified differences between configurations prevent broader conclusions about performance and reliability.
