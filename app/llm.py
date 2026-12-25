
import json
from groq import Groq
from dotenv import load_dotenv

from app.database import (
    get_order_by_customer,
    cancel_order,
    request_return,
    create_refund,
    get_refund_by_order
)

load_dotenv()

client = Groq()
MODEL = "openai/gpt-oss-20b"

# Temporary confirmation storage.
# Key = customer_id
# Value = {"action": action_name, "order_id": order_id}
pending_actions = {}


# --------------------------------
# AI TOOLS
# --------------------------------

def order_id_schema():
    return {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "integer",
                "description": "The customer's order ID"
            }
        },
        "required": ["order_id"],
        "additionalProperties": False
    }


tools = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Get the status and details of an order belonging to the authenticated customer.",
            "parameters": order_id_schema()
        }
    },
    {
        "type": "function",
        "function": {
            "name": "request_order_cancellation",
            "description": "Check whether an order can be cancelled. Ask for confirmation before cancellation.",
            "parameters": order_id_schema()
        }
    },
    {
        "type": "function",
        "function": {
            "name": "request_return_confirmation",
            "description": "Check whether an order is eligible for return. Ask for confirmation before submitting the return.",
            "parameters": order_id_schema()
        }
    },
    {
        "type": "function",
        "function": {
            "name": "request_refund_confirmation",
            "description": "Check whether a refund can be initiated for an order. Ask for confirmation before initiating it.",
            "parameters": order_id_schema()
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_refund_status",
            "description": "Get the refund amount and current status for an order belonging to the authenticated customer.",
            "parameters": order_id_schema()
        }
    }
]


# --------------------------------
# CONFIRMATION HANDLER
# --------------------------------

def handle_pending_action(message, customer_id):

    answer = message.lower().strip().rstrip(" .!?")

    yes_responses = {
        "yes",
        "yes confirm",
        "confirm",
        "please confirm",
        "please proceed",
        "yes proceed",
        "yes do it",
        "confirm it"
    }

    no_responses = {
        "no",
        "no thanks",
        "don't",
        "do not",
        "cancel the request",
        "no, cancel",
        "stop"
    }

    pending = pending_actions.get(customer_id)

    if not pending:
        return None

    action = pending["action"]
    order_id = pending["order_id"]

    if answer in no_responses:
        del pending_actions[customer_id]

        return (
            f"Okay, I have not completed the {action.replace('_', ' ')} "
            f"for order {order_id}."
        )

    if answer not in yes_responses:
        return (
            f"You have a pending {action.replace('_', ' ')} "
            f"for order {order_id}. Please reply with 'Yes' to confirm "
            "or 'No' to cancel the request."
        )

    # Remove the pending action before executing it.
    del pending_actions[customer_id]

    # Execute the confirmed action.
    if action == "cancel_order":
        result = cancel_order(order_id, customer_id)

        if result == "success":
            return f"Your order {order_id} has been successfully cancelled."

        if result == "not_allowed":
            return f"Sorry, order {order_id} can no longer be cancelled."

        return "Sorry, I couldn't find that order."

    elif action == "request_return":
        result = request_return(order_id, customer_id)

        if result == "success":
            return f"Your return request for order {order_id} has been submitted successfully."

        if result == "not_allowed":
            return f"Sorry, order {order_id} is no longer eligible for return."

        return "Sorry, I couldn't find that order."

    elif action == "create_refund":
        result = create_refund(order_id, customer_id)

        if isinstance(result, dict):
            return (
                f"Your refund for order {order_id} has been initiated. "
                f"The refund amount is ₹{result['amount']}. "
                f"Current status: {result['status']}."
            )

        if result == "already_exists":
            return f"A refund has already been initiated for order {order_id}."

        if result == "not_allowed":
            return f"Sorry, a refund cannot currently be initiated for order {order_id}."

        return "Sorry, I couldn't find that order."

    return "Sorry, I couldn't process your request."


# --------------------------------
# MAIN SUPPORT AGENT
# --------------------------------

def run_support_agent(message: str, customer_id: int):

    # STEP 1: Handle pending confirmation first.

    if customer_id in pending_actions:
        return handle_pending_action(message, customer_id)

    # STEP 2: Send the customer's message to AI.

    messages = [
        {
            "role": "system",
            "content": """
            You are Ava, a friendly e-commerce customer support assistant.

            Help customers with their orders, cancellations, returns and refunds.

            RULES:

            1. For order details, use get_order_status.
            2. For cancellation requests, use request_order_cancellation.
            3. For return requests, use request_return_confirmation.
            4. For refund initiation, use request_refund_confirmation.
            5. For refund tracking, use get_refund_status.

            IMPORTANT:

            - Never invent order information.
            - Never invent refund information.
            - Always use the appropriate tool when order information is needed.
            - Cancellation, return and refund tools only check eligibility
              and request confirmation. They do not execute the action.
            - Always ask the customer for explicit confirmation.
            - Never claim an action succeeded until the backend confirms it.
            - Refund initiation is simulated in this prototype.
            - Keep your responses simple, polite and helpful.
            """
        },
        {
            "role": "user",
            "content": message
        }
    ]

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    ai_message = response.choices[0].message

    # STEP 3: Execute requested tools.

    if ai_message.tool_calls:

        messages.append(ai_message)

        for tool_call in ai_message.tool_calls:

            tool_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            order_id = arguments["order_id"]

            order = get_order_by_customer(
                order_id,
                customer_id
            )

            result = None

            # TOOL 1: Get order status.

            if tool_name == "get_order_status":

                if order is None:
                    result = {"error": "Order not found"}
                else:
                    result = order

            # TOOL 2: Request cancellation.

            elif tool_name == "request_order_cancellation":

                if order is None:
                    result = {"error": "Order not found"}

                elif order["status"] != "Processing":
                    result = {
                        "error": "Order cannot be cancelled.",
                        "current_status": order["status"]
                    }

                else:
                    pending_actions[customer_id] = {
                        "action": "cancel_order",
                        "order_id": order_id
                    }

                    result = {
                        "message": "Order is eligible for cancellation.",
                        "status": "Awaiting customer confirmation"
                    }

            # TOOL 3: Request return.

            elif tool_name == "request_return_confirmation":

                if order is None:
                    result = {"error": "Order not found"}

                elif order["status"] != "Delivered":
                    result = {
                        "error": "Order is not eligible for return.",
                        "current_status": order["status"]
                    }

                else:
                    pending_actions[customer_id] = {
                        "action": "request_return",
                        "order_id": order_id
                    }

                    result = {
                        "message": "Order is eligible for return.",
                        "status": "Awaiting customer confirmation"
                    }

            # TOOL 4: Request refund.

            elif tool_name == "request_refund_confirmation":

                if order is None:
                    result = {"error": "Order not found"}

                elif order["status"] != "Return Requested":
                    result = {
                        "error": "Refund cannot currently be initiated.",
                        "current_status": order["status"]
                    }

                else:
                    existing_refund = get_refund_by_order(
                        order_id,
                        customer_id
                    )

                    if existing_refund:
                        result = {
                            "message": "A refund already exists.",
                            "refund": existing_refund
                        }

                    else:
                        pending_actions[customer_id] = {
                            "action": "create_refund",
                            "order_id": order_id
                        }

                        result = {
                            "message": "Refund is eligible for initiation.",
                            "status": "Awaiting customer confirmation"
                        }

            # TOOL 5: Get refund status.

            elif tool_name == "get_refund_status":

                refund = get_refund_by_order(
                    order_id,
                    customer_id
                )

                if refund is None:
                    result = {
                        "error": "No refund record found for this order."
                    }
                else:
                    result = refund

            else:
                result = {"error": "Unknown tool"}

            # Send tool result back to AI.

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

        # STEP 4: Ask AI to generate final response.

        final_response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools
        )

        return final_response.choices[0].message.content

    return ai_message.content
