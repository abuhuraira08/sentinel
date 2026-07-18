"""
Incident Response Agent

Converts diagnosis into recommended actions.
"""


def create_response(diagnosis):

    responses = []


    for item in diagnosis:

        actions = []


        problems = [
            x["problem"]
            for x in item["diagnosis"]
        ]


        if "High CPU usage" in problems:

            actions.append(
                "Check running processes consuming CPU"
            )

            actions.append(
                "Review recent deployments and heavy queries"
            )


        if "High memory usage" in problems:

            actions.append(
                "Check memory consuming services"
            )

            actions.append(
                "Investigate possible memory leaks"
            )


        if "Application/System errors" in problems:

            actions.append(
                "Analyze application logs"
            )

            actions.append(
                "Check affected services and dependencies"
            )


        priority = item["severity"]


        responses.append({

            "server_id":
            item["server_id"],

            "hostname":
            item["hostname"],

            "priority":
            priority,

            "recommended_actions":
            actions

        })


    return responses