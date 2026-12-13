# P06 — Distribution, Quality & Scaling

> Phân phối skill tin cậy, dễ tìm, dễ cài và mở rộng dữ liệu chỉ khi đã chứng minh giá trị UX.

**Đối chiếu ngày 13/12/2026:** tài liệu đến `47ac1f8` (#26). Mã SHA trong từng mục là mốc đối chiếu hoặc chạy thử tương ứng, không phải kết quả kiểm thử lại trên toàn bộ `main`. Phiên bản khai báo 0.5.0 vẫn ở mức **useful alpha**, chưa phê duyệt phát hành.

## Kết quả cần đạt

Docs/packaging/release nhất quán, CI hữu ích, không tăng phức tạp không cần thiết.

## Task breakdown

Mỗi task nên làm thành một issue/PR nhỏ. `[x]` chỉ xác nhận đúng tiêu chí và phạm vi bằng chứng ghi tại task; `[ ]` là chưa đạt hoặc chưa đủ bằng chứng. Task có thể còn **MỘT PHẦN** dù DoD trên fixture đã đạt, khi đầu ra hướng dẫn hoặc coverage dự kiến vẫn thiếu. Không suy ra phase hoàn tất từ việc file đã tồn tại.

### P06-01 — Định nghĩa rule format & provenance

- **Ưu tiên:** `P1` · **Trạng thái:** MỘT PHẦN · **Phụ thuộc:** P02-10.
- **Bằng chứng / còn thiếu:** [Thử nghiệm bốn quyết định](../decision-rules/README.md) có [JSON Schema](../decision-rules/pilot.schema.json) và hướng dẫn kiểm tra ID, nguồn, liên kết đến tình huống đối chứng. Mức đánh giá là `INFERRED`, chỉ áp dụng cho Data display và Forms. [Playbook](../../references/decisions/) vẫn là nguồn chính; chưa kiểm tra mọi rule, xung đột hay nguồn gốc toàn bộ ví dụ.
- **Các bước thực hiện:**
  1. Nếu số rule tăng, chuẩn hóa ID/category/applicability/anti-pattern/evidence/updated-at ở YAML/JSON/CSV.
  2. Giữ riêng design decision, browser compatibility và stack implementation.
  3. Viết data validator (duplicate IDs, broken links, conflict/cross-reference).
- **Đầu ra/file dự kiến:**
  - `references/rules/schema.md` hoặc `data/rules/`
  - Rule validation tests
- **Definition of Done (DoD):**
  - [ ] Mỗi rule có điều kiện/contraindication rõ.
  - [ ] Không sao chép nội dung bên thứ ba thiếu giấy phép/ghi nhận.
- **Không được coi là hoàn thành nếu:** kết quả chỉ là đề xuất chưa được kiểm chứng ở mức mà task yêu cầu.

### P06-02 — Đánh giá có cần search/retrieval engine

- **Ưu tiên:** `P2` · **Trạng thái:** CHƯA ĐO; hiện tiếp tục direct references · **Phụ thuộc:** P06-01.
- **Bằng chứng / còn thiếu:** [SKILL](../../SKILL.md) hoạt động qua relative references và không phụ thuộc search CLI; [roadmap](../roadmap.md) chưa yêu cầu xây engine. Chưa có retrieval measurements/build-vs-defer experiment; không gọi quyết định tạm thời là evidence-based benchmark.
- **Các bước thực hiện:**
  1. Đo độ dài context và độ chính xác tìm đúng playbook khi catalogue mở rộng.
  2. So sánh direct references/progressive disclosure với search CLI trên benchmark queries.
  3. Chỉ xây search/index khi lợi ích đã rõ.
- **Đầu ra/file dự kiến:**
  - `docs/retrieval-decision.md`
- **Definition of Done (DoD):**
  - [ ] Có quyết định evidence-based build/defer.
  - [x] Nếu defer, skill vẫn hoạt động độc lập không có CLI.
- **Không được coi là hoàn thành nếu:** kết quả chỉ là đề xuất chưa được kiểm chứng ở mức mà task yêu cầu.

### P06-03 — Agent packaging & compatibility

- **Ưu tiên:** `P1` · **Trạng thái:** MỘT PHẦN · **Phụ thuộc:** P01-06, P04-10.
- **Gate 1:** [Kiểm tra gói tại `548a9bf`](../release-process.md) xác nhận 30 tệp, 61 liên kết cục bộ, nâng cấp và khôi phục. [Codex CLI nhận diện skill](../installation/installation-smoke.md) trong fixture không chứng minh mô hình đã đọc hướng dẫn.
- **Gate 2:** [Lần thử cô lập #22](../installation/codex-gate2-isolated-261213.md) tại `548a9bf` kết thúc với mã 1 và 0 sự kiện. Audit bằng mô hình Codex: **NOT RUN**. Thư mục trạng thái CLI không ghi được là một hạn chế quan sát được, chưa xác định là nguyên nhân. Chỉ thử tiếp trên môi trường cô lập được duyệt, có sẵn phiên đăng nhập và thư mục trạng thái dùng được. Giữ nguyên [tiêu chí đọc skill, tài liệu theo task và trả lời trong cùng phiên](../installation/runtime-activation.md).
- **Gate 3:** [Đề xuất pilot](../installation/pilot-results.md) không thay thế [phê duyệt riêng cho task, route, tệp và tiêu chí nghiệm thu](../installation/real-project-pilot.md). Không thay đổi dự án thật để kiểm chứng Gate 2.
- **Các bước thực hiện:**
  1. Ưu tiên 1–2 agent được thử (Codex và Antigravity trên workspace `.agents/skills`).
  2. Kiểm tra path, trigger, reference loading, script invocation và permission model.
  3. Tài liệu cách cài theo agent, tránh tuyên bố hỗ trợ không kiểm chứng.
- **Đầu ra/file dự kiến:**
  - `docs/installation/README.md`
  - `docs/installation/README.vi.md`
  - `docs/installation/real-project-pilot.md`
  - `docs/installation/installation-smoke.md`
  - `docs/installation/pilot-results.md`
- **Definition of Done (DoD):**
  - [x] Có bộ cài an toàn (`scripts/install-skill.py`), test suite (`test_install_skill.py`) và bằng chứng smoke cài đặt Gate 1 đạt PASS.
  - [x] Có [bằng chứng lịch sử](../installation/installation-smoke.md) cho skill v0.1.1 trên Antigravity và hướng dẫn chạy Codex.
  - [ ] Gate 2 cho skill v0.5.0: chưa xác minh phiên mô hình Codex hoặc chạy lại Antigravity trên phiên bản này.
  - [ ] Gate 3: Thực hiện scoped implementation và kiểm chứng mobile/desktop trên flow dự án thật sau khi được người dùng duyệt.
  - [x] Không ép tất cả agent dùng một directory convention; tuân thủ workspace-root `.agents/skills`.
- **Không được coi là hoàn thành nếu:** kết quả chỉ là đề xuất chưa được kiểm chứng ở mức mà task yêu cầu.

### P06-04 — Stack-specific implementation references

- **Ưu tiên:** `P2` · **Trạng thái:** CHƯA TRIỂN KHAI · **Phụ thuộc:** P03-09.
- **Bằng chứng / còn thiếu:** [Task-first React fixtures](../../evals/implementations/task-first/) không thay thế stack implementation guides; chưa có stack guide và proof sử dụng thật theo task.
- **Các bước thực hiện:**
  1. Chốt pattern framework-agnostic trước; chỉ thêm React/Next/Tailwind guide chuyên sâu sau khi có use cases.
  2. Mở rộng Vue/Svelte khi có contributions và test fixtures tương ứng.
  3. Tránh duy trì bảng stack khổng lồ như general-purpose UI library.
- **Đầu ra/file dự kiến:**
  - `references/implementation/stacks/` (nếu cần)
- **Definition of Done (DoD):**
  - [ ] Mỗi stack guide có code/example và kiểm tra sử dụng thật.
  - [ ] Không fork design system của dự án người dùng.
- **Không được coi là hoàn thành nếu:** kết quả chỉ là đề xuất chưa được kiểm chứng ở mức mà task yêu cầu.

### P06-05 — CI gồm metadata, content, lint và eval smoke

- **Ưu tiên:** `P1` · **Trạng thái:** MỘT PHẦN · **Phụ thuộc:** P04-10, P06-01.
- **Đã chạy trên cloud, không phải GitHub Actions:** [#21 tại `3e2904a`](../../tests/reports/mobile-repro-browser-profile-261213.md) sửa focus bị che trong bảng so sánh và bổ sung cấu hình RGB cho Linux. [#20 tại `221a4bc`](../../tests/reports/p06-05-evidence-verifier.md) tích hợp thay đổi này với verifier mới: 11 bản build, 154/154 ca Chromium, 43 cặp ảnh đúng SHA-256 và 62/62 ca từ chối. Không thay ảnh chuẩn hay nới ngưỡng.
- **Chính sách:** [Verifier](../../tests/task-ux/verify-evidence.py) yêu cầu đủ 139 kết quả theo tên ở mốc trên. Bất kỳ ca nào bị bỏ qua đều làm bộ kiểm thử đầy đủ không đạt, kể cả ca ngoài danh sách bắt buộc. Không dùng tổng số test làm điều kiện thay thế.
- **Còn thiếu:** các lượt trên không chứng minh [workflow](../../.github/workflows/validate.yml) đã chạy hoặc nhánh được bảo vệ. Chưa xác nhận đầy đủ kiểm tra lỗi metadata/rule và lịch chạy riêng cho browser/thiết bị. Khi đổi mã ứng viên, chạy lại [quy trình đầy đủ](../../tests/reports/p06-05-evidence-verifier.md#replay-on-a-clean-linux-checkout) với đúng SHA và run ID mới.
- **Các bước thực hiện:**
  1. Gắn required checks: skill metadata, links, rules consistency, fixture build và test smoke.
  2. Tách quick checks trên PR khỏi browser matrix/test device chạy theo lịch hoặc release.
  3. Báo failure kèm log ngắn, artifact dễ xem.
- **Đầu ra/file dự kiến:**
  - `.github/workflows/`
  - CI documentation
- **Definition of Done (DoD):**
  - [ ] CI báo fail đúng khi skill contract bị lỗi.
  - [x] CI không có các bước ngầm phát hành/deploy.
- **Không được coi là hoàn thành nếu:** kết quả chỉ là đề xuất chưa được kiểm chứng ở mức mà task yêu cầu.

### P06-06 — Docs EN/VI, examples và SEO discoverability

- **Ưu tiên:** `P1` · **Trạng thái:** ĐẠT DoD về claims/link nội bộ; rollout một phần · **Phụ thuộc:** P04-10.
- **Bằng chứng / còn thiếu:** đối chiếu [README EN](../../README.md), [README VI](../../README.vi.md) và [validator](../../scripts/validate_skill.py). [Smoke cài đặt](../installation/installation-smoke.md) có phạm vi riêng ở Gate 1. Kiểm tra liên kết không xác nhận activation; chưa xác nhận FAQ và GitHub topics.
- **Các bước thực hiện:**
  1. Đồng bộ README.md và README.vi.md về capability đã thực sự test.
  2. Thêm quickstart 1 prompt, before/after có evidence và FAQ cho vibe coder.
  3. Đặt GitHub topics liên quan mobile-web, mobile-ux, ui-ux, pwa, agent-skills mà không tạo quan hệ giả với repo khác.
- **Đầu ra/file dự kiến:**
  - `README.md`, `README.vi.md`
  - `examples/`
  - GitHub repository topics
- **Definition of Done (DoD):**
  - [x] Không quảng cáo PWA full support khi chỉ có roadmap.
  - [x] Các đường dẫn tài liệu/cách cài hoạt động.
- **Không được coi là hoàn thành nếu:** kết quả chỉ là đề xuất chưa được kiểm chứng ở mức mà task yêu cầu.

### P06-07 — Release, versioning & license compliance

- **Ưu tiên:** `P1` · **Trạng thái:** MỘT PHẦN · **Phụ thuộc:** P06-05, P06-06.
- **HOLD:** [Quy trình và ghi chú dự thảo #24](../release-process.md) đối chiếu `548a9bf`, không phải tag hay quyết định phát hành. [Danh mục phân phối](../release-inventory.md) phân biệt gói cài đặt với mã nguồn, ví dụ, ảnh và phụ thuộc phát triển.
- **Thông báo phông chữ #26:** [Đối chiếu tại `22440ab`](../release-inventory.md#dejavu-sans-fixtures) xác nhận byte của hai phông DejaVu Sans. Khi phân phối kèm phông, giữ cả [thông báo nhúng có phần Arev](../../tests/task-ux/fonts/EMBEDDED-NOTICES.txt) và [thông báo đóng gói](../../tests/task-ux/fonts/LICENSE). Gói skill không cài hai phông này. Chưa hoàn tất duyệt nguồn gốc, quyền sử dụng và thông báo cho toàn bộ nội dung dự kiến phát hành.
- **Các bước thực hiện:**
  1. Chọn SemVer và các mốc scaffold/alpha/verified MVP để release notes không gây hiểu nhầm.
  2. Rà soát third-party examples/assets, copyright và LICENSE notices; không copy code không ghi nguồn.
  3. Tag release khi quality gates có bằng chứng, kèm known limitations.
- **Đầu ra/file dự kiến:**
  - `CHANGELOG.md`
  - `docs/release-process.md`
  - Release tag/notes
- **Definition of Done (DoD):**
  - [ ] Một bản release có đúng feature/test coverage mô tả.
  - [ ] Mọi bên thứ ba cần attribution đều được ghi nhận.
- **Không được coi là hoàn thành nếu:** kết quả chỉ là đề xuất chưa được kiểm chứng ở mức mà task yêu cầu.

### P06-08 — Issue triage, contribution và feedback loop

- **Ưu tiên:** `P2` · **Trạng thái:** MỘT PHẦN · **Phụ thuộc:** P06-06.
- **Bằng chứng / còn thiếu:** [Biểu mẫu chung](../../.github/ISSUE_TEMPLATE/mobile-ux-feedback.yml) và [hướng dẫn phân loại](../decision-rules/README.md) đã có cho lỗi, tình huống mới và đề xuất rule. [Quy tắc đóng góp](../../CONTRIBUTING.md) vẫn áp dụng. Chưa có bằng chứng vận hành vòng phản hồi trên dự án ngoài.
- **Các bước thực hiện:**
  1. Dùng biểu mẫu chung cho tình huống UX, đề xuất rule và báo lỗi; chỉ tách mẫu khi có nhu cầu.
  2. Yêu cầu feedback kèm affected user task, reproduction, observed pattern, browser/viewport và expected behavior.
  3. Ưu tiên cải thiện theo lỗi tái hiện được, không chạy theo style trends.
- **Đầu ra/file dự kiến:**
  - `.github/ISSUE_TEMPLATE/`
  - `CONTRIBUTING.md`
  - Maintainer triage rubric
- **Definition of Done (DoD):**
  - [x] Contributor có thể thêm scenario/rule mà không cần viết engine mới.
  - [x] Không yêu cầu người dùng tải dữ liệu riêng tư lên issue công khai.
- **Không được coi là hoàn thành nếu:** kết quả chỉ là đề xuất chưa được kiểm chứng ở mức mà task yêu cầu.

## Phase exit checklist

- [ ] Tất cả task P0 của phase có bằng chứng và reviewer có thể tái hiện.
- [ ] Mọi thay đổi source giữ nguyên hành vi/nghiệp vụ và desktop ngoài phạm vi đã thống nhất.
- [ ] Documentation, SKILL.md và automated checks (nếu liên quan) được cập nhật nhất quán.
- [x] Các điểm chưa test ghi rõ `NOT RUN`, rủi ro còn lại và task kế tiếp (xem trạng thái/bằng chứng từng task).

Phase chưa đóng: các task bắt buộc hoặc bằng chứng toàn phạm vi còn mở; không đánh dấu các exit gate còn lại chỉ dựa vào structural/browser PASS.

## Handoff cho phase tiếp theo

Theo [thứ tự trên roadmap](../roadmap.md#next-work-in-order): cố định bản ứng viên và kiểm lại bằng chứng, thử Gate 2 khi đủ môi trường, rồi đối chiếu phạm vi phát hành. Theo dõi các điều kiện độc lập:

- [Navigation #25](../../tests/reports/navigation-contract-parity.md): trên đầu vào `548a9bf`, chẩn đoán riêng đạt 7/7 hai lần và bộ kiểm thử điều hướng đạt 8/8. Mã ứng dụng **không giống từng byte** vì chỉ bản đề xuất xóa thông báo lỗi khi người dùng sửa tiêu đề. Giữ nguyên baseline; không coi đây là lợi thế của thiết kế điều hướng.
- [FORM-03 #23](../../evals/tier-b/paired-controls.md): 5/5 kiểm tra điều phối tại `548a9bf` với đầu vào cố định `59ff951`, không gọi mô hình. Tier B **NOT RUN** đến khi có hai môi trường tách biệt được kiểm chứng, hai câu trả lời thật và người chấm độc lập.
- [Bàn giao thiết bị P05](p05-mobile-browser-pwa-specialization.md#device-handoff): thiết bị thật **NOT RUN**. Ghi kết quả theo từng hệ điều hành và chế độ mở; không chuyển kết quả Chromium sang ô thiết bị thật.

## Cross-project feedback mechanism (P06 extension)

A consumer installation now includes only one allowlisted runtime script, `scripts/pilot-evidence.py`, in addition to the established `SKILL.md`, `LICENSE` and `references/**` payload. The [operator runbook](../installation/cross-project-feedback.md) describes offline local export/validate/import and the mandatory human sharing and reviewer gates. No GitHub token, automatic PR, telemetry, source scraping or new CI trigger is introduced. Independently verify use from an actually installed skill before marking this capability production-proven.
