import json
import boto3
import os
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

sns_client = boto3.client('sns')
SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN')


def lambda_handler(event, context):
    """
    Processes DynamoDB Stream events to monitor order status changes.
    Sends SNS alerts for high-value cancelled orders.
    """
    logger.info(f"Received event: {json.dumps(event)}")

    for record in event['Records']:
        try:
            # Skip DELETE events - only process INSERT and MODIFY
            if record['eventName'] == 'REMOVE':
                continue

            # Extract the new image from DynamoDB Stream record
            new_image = record['dynamodb']['NewImage']

            # Parse order attributes (DynamoDB uses format {'S': 'value'} or {'N': '123'})
            status = new_image.get('status', {}).get('S', '')

            # Amount typically comes as a numeric string in DynamoDB
            amount_str = new_image.get('amount', {}).get('N', '0')
            if not amount_str:  # Fallback if it comes as a string attribute
                amount_str = new_image.get('amount', {}).get('S', '0')

            amount = float(amount_str)
            order_id = new_image.get('order_id', {}).get('S', 'Unknown')

            # Business Logic: Alert on cancelled orders over $1000 USD
            if status == 'Cancelled' and amount > 1000:
                logger.warning(
                    f"High value order cancelled! ID: {order_id}, Amount: ${amount}")
                send_alert(order_id, amount)
            else:
                logger.info(
                    f"Order {order_id} processed. Status: {status}, Amount: ${amount} (No alert needed)")

        except Exception as e:
            logger.error(f"Error processing record: {e}")
            # Continue processing other records even if one fails
            continue

    return {
        'statusCode': 200,
        'body': json.dumps('Stream processed successfully')
    }


def send_alert(order_id, amount):
    """
    Sends an SNS notification for high-value cancelled orders.

    Args:
        order_id: The unique identifier of the order
        amount: The order amount in USD
    """
    message = (
        f"⚠️ SUPPORT ALERT ⚠️\n\n"
        f"A high-value order has been cancelled or payment failed.\n"
        f"Order ID: {order_id}\n"
        f"Amount: ${amount:.2f} USD\n"
        f"Action Required: Review cancellation reason and contact customer."
    )

    sns_client.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject=f"Support Ticket: High Value Order {order_id}",
        Message=message
    )
    logger.info(f"SNS alert sent for order {order_id}")
