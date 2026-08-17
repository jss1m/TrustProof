# نص العرض العملي للمحكم — 3 إلى 5 دقائق

افتح `http://localhost:5173/demo`. تأكد من ظهور عبارة **SYNTHETIC DEFENSIVE LAB**.

## 0:00–0:30 — المشكلة

> تغيير كلمة مرور الهوية المخترقة وإلغاء جلساتها لا يزيل بالضرورة الصلاحيات التي أنشأها المهاجم. قد تبقى منحة OAuth أو مفتاح تطبيق أو عضوية مميزة فعالة. لذلك فإن الاحتواء لا يثبت الإغلاق.

## 0:30–1:00 — TrustProof

> TrustProof ليس منصة رصد أو IAM جديدة. إنه طبقة تحقق مستقلة ومحددة بنطاق الحادث. يعيد قراءة الحالة الحالية، ويربطها بتاريخ التغيير وسياق الحادث، ثم يسأل: هل الأدلة تدعم إغلاق الحادث، وما حدود هذه الأدلة؟

أشر إلى تسلسل: Identity compromise → SOC remediation → Reported success → Independent re-check → Closure decision.

## 1:00–2:00 — الحادث والمعالجة الجزئية

1. اضغط **Simulate identity compromise**.
2. وضّح أن المختبر أنشأ MFA Method وOAuth Grant وService Principal Credential وPrivileged Group Membership.
3. اضغط **Run partial remediation**.
4. وضّح أن ثلاث صلاحيات أزيلت وأن OAuth سُجلت معالجته كناجحة لكنه بقي فعالًا.
5. اضغط **Run TrustProof verification**.

النتيجة المتوقعة والفعلية: `CLOSURE_FAILED` مع مسار OAuth واحد.

## 2:00–3:30 — الدليل ومسار الصلاحية

اعرض بطاقة Residual Authority ثم افتح **Evidence explorer**:

- الهوية الأصلية: `alice@trustproof.lab`.
- التطبيق: `Finance-OAuth-App`.
- الصلاحية: `Mail.ReadWrite`.
- المورد: `Executive-Mailbox`.
- ادعاء المعالجة: `REPORTED_SUCCESS`.
- الحالة الحالية: `ACTIVE`.
- الأدلة: حدث تاريخي وحالة حالية مع أزمنة وبصمات سلامة.

انتقل إلى Incident detail لعرض Compromise Horizon وAuthority Graph، ثم إلى Coverage Map لتوضيح أن الحكم مقيد بـMock Entra والنطاق المعلن.

## 3:30–4:30 — المعالجة النهائية

ارجع إلى Demo Mode:

1. اضغط **Remove residual OAuth grant**.
2. اضغط **Re-run authoritative verification**.

النتيجة المتوقعة والفعلية: `VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE` مع صفر نتائج حالية.

## 4:30–5:00 — الخلاصة

> TrustProof لا يسأل هل نُفذت المعالجة فقط؛ بل يسأل هل الأدلة تدعم إغلاق حادث الهوية. التقييم الفاشل يبقى محفوظًا، والتقييم الجديد يثبت فقط ما أمكن التحقق منه ضمن النطاق الملحوظ.

اختم بوضوح: النموذج اصطناعي، وMicrosoft Graph الحقيقي والتجربة المؤسسية والتحقق التجاري مراحل مستقبلية.

