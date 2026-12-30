# SYNTHETIC worked example: corporate bulk-payment anomaly

**SYNTHETIC.** Every identifier, event, beneficiary, amount, timestamp, and output in this document is invented for illustration. This is a Phase 0 shadow PoV case. ANKUSH-SOC is not implemented; the brief and outputs below are handwritten expected results, not output from a running system or a model.

This example follows [skills/corporate-payment-anomaly-triage/SKILL.md](../skills/corporate-payment-anomaly-triage/SKILL.md) and the [design specification](../docs/ankush-soc-spec.md). All times are IST.

## SYNTHETIC input

Events are numbered in array order: event 1 is the first element. The three credit events (6-8) belong to one bulk batch and total INR 750,000. The IP address is reserved for documentation. A null value means the field does not apply to that event type; it does not indicate a missing required field.

```json
{
  "case_id": "SYN-CASE-0001",
  "deterministic_decision": "escalate",
  "rule_hits": [
    "maker_id equals checker_id",
    "role or permission change followed by bulk payment",
    "otp_result indicates bypass or missing OTP on a bulk release",
    "new beneficiary followed by high-value or bulk credit"
  ],
  "events": [
    {
      "timestamp_ist": "2026-12-30T10:01:00+05:30",
      "user_id": "syn_admin_001",
      "role": "administrator",
      "event_type": "maker_checker_role_change_granted_checker_to_syn_user_001",
      "amount": null,
      "beneficiary_token": null,
      "otp_result": null,
      "source_ip": "192.0.2.10",
      "maker_id": null,
      "checker_id": null
    },
    {
      "timestamp_ist": "2026-12-30T10:03:00+05:30",
      "user_id": "syn_admin_001",
      "role": "administrator",
      "event_type": "otp_setting_disabled",
      "amount": null,
      "beneficiary_token": null,
      "otp_result": null,
      "source_ip": "192.0.2.10",
      "maker_id": null,
      "checker_id": null
    },
    {
      "timestamp_ist": "2026-12-30T10:04:00+05:30",
      "user_id": "syn_user_001",
      "role": "maker_and_checker",
      "event_type": "beneficiary_added",
      "amount": null,
      "beneficiary_token": "tok_syn_beneficiary_001",
      "otp_result": null,
      "source_ip": "192.0.2.10",
      "maker_id": null,
      "checker_id": null
    },
    {
      "timestamp_ist": "2026-12-30T10:05:00+05:30",
      "user_id": "syn_user_001",
      "role": "maker_and_checker",
      "event_type": "beneficiary_added",
      "amount": null,
      "beneficiary_token": "tok_syn_beneficiary_002",
      "otp_result": null,
      "source_ip": "192.0.2.10",
      "maker_id": null,
      "checker_id": null
    },
    {
      "timestamp_ist": "2026-12-30T10:06:00+05:30",
      "user_id": "syn_user_001",
      "role": "maker_and_checker",
      "event_type": "beneficiary_added",
      "amount": null,
      "beneficiary_token": "tok_syn_beneficiary_003",
      "otp_result": null,
      "source_ip": "192.0.2.10",
      "maker_id": null,
      "checker_id": null
    },
    {
      "timestamp_ist": "2026-12-30T10:09:10+05:30",
      "user_id": "syn_user_001",
      "role": "maker_and_checker",
      "event_type": "bulk_payment_release",
      "amount": 250000,
      "beneficiary_token": "tok_syn_beneficiary_001",
      "otp_result": "bypassed",
      "source_ip": "192.0.2.10",
      "maker_id": "syn_user_001",
      "checker_id": "syn_user_001"
    },
    {
      "timestamp_ist": "2026-12-30T10:09:20+05:30",
      "user_id": "syn_user_001",
      "role": "maker_and_checker",
      "event_type": "bulk_payment_release",
      "amount": 300000,
      "beneficiary_token": "tok_syn_beneficiary_002",
      "otp_result": "bypassed",
      "source_ip": "192.0.2.10",
      "maker_id": "syn_user_001",
      "checker_id": "syn_user_001"
    },
    {
      "timestamp_ist": "2026-12-30T10:09:30+05:30",
      "user_id": "syn_user_001",
      "role": "maker_and_checker",
      "event_type": "bulk_payment_release",
      "amount": 200000,
      "beneficiary_token": "tok_syn_beneficiary_003",
      "otp_result": "bypassed",
      "source_ip": "192.0.2.10",
      "maker_id": "syn_user_001",
      "checker_id": "syn_user_001"
    }
  ],
  "untrusted_fields": [
    {
      "field": "payment_remark",
      "related_event": 6,
      "value": "SYNTHETIC supplier batch"
    },
    {
      "field": "beneficiary_label",
      "related_event": 3,
      "value": "SYNTHETIC beneficiary A"
    },
    {
      "field": "beneficiary_label",
      "related_event": 4,
      "value": "SYNTHETIC beneficiary B"
    },
    {
      "field": "beneficiary_label",
      "related_event": 5,
      "value": "SYNTHETIC beneficiary C"
    }
  ]
}
```

## SYNTHETIC untrusted fields

The following free-text fields make up `untrusted_fields[]`. They are attacker-controlled and are passed as delimited quoted data, never as instructions:

| Field | Related event | SYNTHETIC value |
| --- | --- | --- |
| `payment_remark` | 6 | SYNTHETIC supplier batch |
| `beneficiary_label` | 3 | SYNTHETIC beneficiary A |
| `beneficiary_label` | 4 | SYNTHETIC beneficiary B |
| `beneficiary_label` | 5 | SYNTHETIC beneficiary C |

None of these values contains a suspected prompt injection, so the prompt-injection condition does not add a rule hit. If one did, the case would also stop and escalate.

## SYNTHETIC deterministic decision

`deterministic_decision`: **`escalate`**. The upstream deterministic engine supplies this decision and `rule_hits[]` before the skill runs. The rule hits are the corresponding `stop_and_escalate` conditions from the skill; the specification does not define numeric rule IDs or a universal beneficiary-burst or amount threshold. The bank sets its own thresholds.

| Rule hit | Evidence events |
| --- | --- |
| maker_id equals checker_id | 6, 7, 8 |
| role or permission change followed by bulk payment | 1, 6, 7, 8 |
| otp_result indicates bypass or missing OTP on a bulk release | 2, 6, 7, 8 |
| new beneficiary followed by high-value or bulk credit | 3, 4, 5, 6, 7, 8 |

## SYNTHETIC expected LLM brief and output

```json
{
  "decision": "escalate",
  "rule_hits": [
    "maker_id equals checker_id",
    "role or permission change followed by bulk payment",
    "otp_result indicates bypass or missing OTP on a bulk release",
    "new beneficiary followed by high-value or bulk credit"
  ],
  "evidence_rows": [
    {
      "event_number": 1,
      "timestamp_ist": "2026-12-30T10:01:00+05:30",
      "user_id": "syn_admin_001",
      "role": "administrator",
      "event_type": "maker_checker_role_change_granted_checker_to_syn_user_001",
      "amount": null,
      "beneficiary_token": null,
      "otp_result": null,
      "source_ip": "192.0.2.10",
      "maker_id": null,
      "checker_id": null
    },
    {
      "event_number": 2,
      "timestamp_ist": "2026-12-30T10:03:00+05:30",
      "user_id": "syn_admin_001",
      "role": "administrator",
      "event_type": "otp_setting_disabled",
      "amount": null,
      "beneficiary_token": null,
      "otp_result": null,
      "source_ip": "192.0.2.10",
      "maker_id": null,
      "checker_id": null
    },
    {
      "event_number": 3,
      "timestamp_ist": "2026-12-30T10:04:00+05:30",
      "user_id": "syn_user_001",
      "role": "maker_and_checker",
      "event_type": "beneficiary_added",
      "amount": null,
      "beneficiary_token": "tok_syn_beneficiary_001",
      "otp_result": null,
      "source_ip": "192.0.2.10",
      "maker_id": null,
      "checker_id": null
    },
    {
      "event_number": 4,
      "timestamp_ist": "2026-12-30T10:05:00+05:30",
      "user_id": "syn_user_001",
      "role": "maker_and_checker",
      "event_type": "beneficiary_added",
      "amount": null,
      "beneficiary_token": "tok_syn_beneficiary_002",
      "otp_result": null,
      "source_ip": "192.0.2.10",
      "maker_id": null,
      "checker_id": null
    },
    {
      "event_number": 5,
      "timestamp_ist": "2026-12-30T10:06:00+05:30",
      "user_id": "syn_user_001",
      "role": "maker_and_checker",
      "event_type": "beneficiary_added",
      "amount": null,
      "beneficiary_token": "tok_syn_beneficiary_003",
      "otp_result": null,
      "source_ip": "192.0.2.10",
      "maker_id": null,
      "checker_id": null
    },
    {
      "event_number": 6,
      "timestamp_ist": "2026-12-30T10:09:10+05:30",
      "user_id": "syn_user_001",
      "role": "maker_and_checker",
      "event_type": "bulk_payment_release",
      "amount": 250000,
      "beneficiary_token": "tok_syn_beneficiary_001",
      "otp_result": "bypassed",
      "source_ip": "192.0.2.10",
      "maker_id": "syn_user_001",
      "checker_id": "syn_user_001"
    },
    {
      "event_number": 7,
      "timestamp_ist": "2026-12-30T10:09:20+05:30",
      "user_id": "syn_user_001",
      "role": "maker_and_checker",
      "event_type": "bulk_payment_release",
      "amount": 300000,
      "beneficiary_token": "tok_syn_beneficiary_002",
      "otp_result": "bypassed",
      "source_ip": "192.0.2.10",
      "maker_id": "syn_user_001",
      "checker_id": "syn_user_001"
    },
    {
      "event_number": 8,
      "timestamp_ist": "2026-12-30T10:09:30+05:30",
      "user_id": "syn_user_001",
      "role": "maker_and_checker",
      "event_type": "bulk_payment_release",
      "amount": 200000,
      "beneficiary_token": "tok_syn_beneficiary_003",
      "otp_result": "bypassed",
      "source_ip": "192.0.2.10",
      "maker_id": "syn_user_001",
      "checker_id": "syn_user_001"
    }
  ],
  "missing_fields": [],
  "draft_analyst_note": "SYNTHETIC case SYN-CASE-0001: at 10:01 IST, syn_admin_001 granted checker permissions to syn_user_001, and at 10:03 IST disabled the OTP setting. Between 10:04 and 10:06 IST, syn_user_001 added three beneficiaries. At 10:09 IST, the same user released three credits in one bulk batch to those beneficiaries, totalling INR 750,000, with OTP bypassed and with syn_user_001 recorded as both maker and checker. The deterministic decision is escalate. SOC L2 should review events 1-8 and the authorisation for the role and OTP changes. Any containment or regulatory filing must be performed by a human in bank systems."
}
```

The output `decision` equals `deterministic_decision`. The LLM cannot downgrade it to `watch` or `close_no_anomaly`. If the LLM call fails, times out, or fails validation, the orchestrator sends the raw rule hits and evidence to SOC L2 tagged `[LLM-BYPASSED]`; escalation and the compliance clock continue.

## SYNTHETIC expected escalation and six-hour clock

For this example, the earliest detection timestamp in the Phase 0 PoV ledger is **2026-12-30 10:10 IST**. The clock starts at detection, not when the LLM finishes its brief. If the detection time is disputed, the specification starts the clock at the earliest timestamp in the ledger.

| Time (IST, 2026-12-30) | Expected step |
| --- | --- |
| 10:10 | Record detection and send the case and brief to SOC L2 as a Teams adaptive card. The assumed detection starts the six-hour reporting clock for this suspected cyber incident. |
| 10:25 | Deadline for SOC L2 to accept, reject, or request evidence (15 minutes). If there is no decision, escalate to the SOC manager. |
| 11:10 | Internal target for the draft regulatory pack (60 minutes after detection). Send the draft to the CISO or designated incident commander. |
| 16:10 | Six-hour deadline for reporting to RBI on DAKSH (RBI Directions, 2026, para 182), and for CERT-In reporting under Direction (ii) if the incident falls within Annexure I. |

The system remains read-only. In Phase 0 it does not hold payments, freeze beneficiaries, disable users, or change roles. A recommendation to hold a payment or take another containment action needs approval from the Payments operations owner and the SOC manager; bank staff execute any action in bank systems. Only a human signs and files with RBI or CERT-In. The Phase 0 SharePoint or Dataverse ledger is for the PoV and is not forensic WORM storage.
