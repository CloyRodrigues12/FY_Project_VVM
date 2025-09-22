import re
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
import string
from db_utils import get_db_connection # CORRECTED IMPORT

# --- NLP Pre-processing ---
def process_query(query):
    """
    Processes a natural language query to extract intents and entities.
    """
    tokens = word_tokenize(query.lower())
    stop_words = set(stopwords.words('english'))
    punctuation = set(string.punctuation)
    
    filtered_tokens = [
        token for token in tokens 
        if token not in stop_words and token not in punctuation
    ]

    intent = classify_intent(filtered_tokens)
    entities = extract_entities(filtered_tokens)
    
    return {"intent": intent, "entities": entities}

def classify_intent(tokens):
    """
    Classifies the user's intent based on keywords in the tokens.
    """
    if any(word in tokens for word in ["count", "total", "how many"]):
        return "get_student_count"
    if any(word in tokens for word in ["defaulters", "overdue", "unpaid"]):
        return "get_fee_defaulters"
    if any(word in tokens for word in ["distribution", "pie chart", "breakdown"]):
        if "gender" in tokens:
            return "get_gender_distribution"
        if "course" in tokens:
            return "get_course_revenue"
    if "list" in tokens or "show me" in ' '.join(tokens):
        return "get_list"
    
    return "unknown"

def extract_entities(tokens):
    """
    Extracts relevant entities (like institution, course, etc.) from the tokens.
    """
    entities = {}
    
    institution_map = {"vva": "VVA", "sdcce": "SDCCE", "rms": "RMS", "grkcl": "GRKCL"}
    for token in tokens:
        if token in institution_map:
            entities['institution_code'] = institution_map[token]

    course_map = {"bcom": "B.Com", "science": "Science", "commerce": "Commerce"}
    for token in tokens:
        if token in course_map:
            entities['course_name'] = course_map[token]
            
    return entities

def execute_query(intent_data):
    """
    Executes a database query based on the classified intent and entities.
    """
    db_conn = get_db_connection()
    cursor = db_conn.cursor(dictionary=True)

    intent = intent_data.get("intent")
    entities = intent_data.get("entities")
    
    base_query = ""
    where_clauses = []
    params = []

    if intent == "get_student_count":
        base_query = "SELECT COUNT(*) as count FROM students_details_master"
        if 'institution_code' in entities:
            where_clauses.append("institution_code = %s")
            params.append(entities['institution_code'])

        if where_clauses:
            base_query += " WHERE " + " AND ".join(where_clauses)
            
        cursor.execute(base_query, params)
        result = cursor.fetchone()
        count = result['count']
        cursor.close()
        db_conn.close()
        return {"text": f"There are a total of {count} students."}

    elif intent == "get_fee_defaulters":
        base_query = "SELECT student_name, total_amt - amount_paid as due FROM student_fee_transactions WHERE payment_status IN ('UNPAID', 'PARTIAL_PAID') AND due_date < CURDATE()"
        if 'institution_code' in entities:
            where_clauses.append("institution_code = %s")
            params.append(entities['institution_code'])

        if where_clauses:
            base_query += " AND " + " AND ".join(where_clauses)
            
        base_query += " ORDER BY due DESC LIMIT 5"
        
        cursor.execute(base_query, params)
        results = cursor.fetchall()
        
        if not results:
            cursor.close()
            db_conn.close()
            return {"text": "There are no students with overdue fees."}

        response_text = "Here are the top 5 students with overdue fees:\n"
        for row in results:
            # Safely format the due amount, handling potential None values
            due_amount = row.get('due')
            formatted_due = f"₹{due_amount:,.2f}" if due_amount is not None else "N/A"
            response_text += f"- {row.get('student_name', 'Unknown')}: {formatted_due}\n"
        
        cursor.close()
        db_conn.close()
        return {"text": response_text}

    else:
        cursor.close()
        db_conn.close()
        return {"text": "I'm sorry, I could not understand that request. You can ask questions like 'How many students are there?' or 'Show me the fee defaulters'."}