import json
import boto3
import uuid

# Initialize the DynamoDB resource
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('Tasks')

def lambda_handler(event, context):
    http_method = event.get('httpMethod')
    
    # [READ] Handle GET Request
    if http_method == 'GET':
        try:
            response = table.scan()
            return build_response(200, response.get('Items', []))
        except Exception as e:
            return build_response(500, {'error': str(e)})

    # [CREATE] Handle POST Request
    elif http_method == 'POST':
        try:
            body = json.loads(event['body'])
            task_id = str(uuid.uuid4())
            
            table.put_item(
                Item={
                    'taskId': task_id,
                    'task_name': body['task_name'],
                    'status': 'pending'
                }
            )
            return build_response(201, {'message': 'Task created!', 'taskId': task_id})
        except Exception as e:
            return build_response(500, {'error': str(e)})

    # [UPDATE] Handle PUT Request
    elif http_method == 'PUT':
        try:
            body = json.loads(event['body'])
            task_id = body['taskId']
            new_status = body['status']
            
            # Update the item using aliases to avoid the "status" reserved word error
            table.update_item(
                Key={
                    'taskId': task_id
                },
                UpdateExpression='SET #s = :val',
                ExpressionAttributeNames={
                    '#s': 'status' # Maps the nickname #s to the actual 'status' column
                },
                ExpressionAttributeValues={
                    ':val': new_status # Maps the value we want to inject
                }
            )
            return build_response(200, {'message': f'Task {task_id} updated successfully!'})
        except Exception as e:
            return build_response(500, {'error': str(e)})

    # [DELETE] Handle DELETE Request
    elif http_method == 'DELETE':
        try:
            query_params = event.get('queryStringParameters')
            if not query_params or 'taskId' not in query_params:
                return build_response(400, {'error': 'Missing taskId parameter'})
            
            task_id = query_params['taskId']
            
            table.delete_item(
                Key={
                    'taskId': task_id
                }
            )
            return build_response(200, {'message': f'Task {task_id} successfully deleted!'})
        except Exception as e:
            return build_response(500, {'error': str(e)})
            
    # Handle unsupported methods
    else:
        return build_response(405, {'message': 'Method Not Allowed'})

def build_response(status_code, body):
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*'
        },
        'body': json.dumps(body)
    }