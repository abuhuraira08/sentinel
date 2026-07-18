import os
import json


BASE_DIR = os.path.dirname(os.path.dirname(__file__))

KNOWLEDGE_DIR = os.path.join(
    BASE_DIR,
    "knowledge_base"
)


def load_knowledge(filename):

    path = os.path.join(
        KNOWLEDGE_DIR,
        filename
    )

    with open(path, "r", encoding="utf-8") as file:
        return file.read()



cpu_knowledge = load_knowledge("cpu.md")

memory_knowledge = load_knowledge("memory.md")

logs_knowledge = load_knowledge("logs.md")



def diagnose(anomaly):

    diagnosis = []

    reasons = " ".join(
        anomaly["reasons"]
    ).lower()


    if "cpu" in reasons:

        diagnosis.append({

            "problem": "High CPU usage",

            "possible_causes": cpu_knowledge

        })


    if "memory" in reasons:

        diagnosis.append({

            "problem": "High memory usage",

            "possible_causes": memory_knowledge

        })


    if "error" in reasons or "critical" in reasons:

        diagnosis.append({

            "problem": "Application/System errors",

            "possible_causes": logs_knowledge

        })


    return {

        "server_id": anomaly["server_id"],

        "hostname": anomaly["hostname"],

        "severity": anomaly["severity"],

        "diagnosis": diagnosis

    }



def diagnose_multiple(anomalies):

    reports = []


    for anomaly in anomalies:

        reports.append(
            diagnose(anomaly)
        )


    return reports



# Test only when running this file directly

if __name__ == "__main__":


    test_anomaly = {

        "server_id": "srv-005",

        "hostname": "db-primary-01",

        "severity": "CRITICAL",

        "reasons": [

            "CPU at 97.8%",

            "memory at 95.1%",

            "2 ERROR log(s)"

        ]

    }


    result = diagnose(
        test_anomaly
    )


    print(
        json.dumps(
            result,
            indent=4
        )
    )