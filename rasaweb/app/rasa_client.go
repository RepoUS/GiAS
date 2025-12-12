package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io/ioutil"
	"log"
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
)

type RasaMessage struct {
	Sender  string                 `json:"sender"`
	Message string                 `json:"message"`
	Metadata map[string]interface{} `json:"metadata,omitempty"`
}

type RasaResponse struct {
	Text string `json:"text"`
}

type ChatRequest struct {
	Message       string `json:"message"`
	Sender        string `json:"sender"`
	ASL           string `json:"asl,omitempty"`
	ASLID         string `json:"asl_id,omitempty"`
	UserID        string `json:"user_id,omitempty"`
	CodiceFiscale string `json:"codice_fiscale,omitempty"`
	Username      string `json:"username,omitempty"`
}

type ChatResponse struct {
	Message string `json:"message"`
	Status  string `json:"status"`
	Error   string `json:"error,omitempty"`
}

func SendToRasa(message, sender, rasaURL string, timeout int, context map[string]interface{}) ([]RasaResponse, error) {
	fullURL := rasaURL + "/webhooks/rest/webhook"
	log.Printf("RASA_REQUEST: sender=%s, message=%s, url=%s, full_endpoint=%s, timeout=%ds", sender, message, rasaURL, fullURL, timeout)

	rasaMessage := RasaMessage{
		Sender:   sender,
		Message:  message,
		Metadata: context,
	}

	if context != nil && len(context) > 0 {
		log.Printf("RASA_CONTEXT: context=%+v", context)
	}

	jsonData, err := json.Marshal(rasaMessage)
	if err != nil {
		log.Printf("RASA_ERROR: Failed to marshal request - sender=%s, error=%v", sender, err)
		return nil, fmt.Errorf("error marshaling message: %v", err)
	}

	log.Printf("RASA_SEND: JSON payload=%s", string(jsonData))

	client := &http.Client{
		Timeout: time.Duration(timeout) * time.Second,
	}

	start := time.Now()
	resp, err := client.Post(fullURL, "application/json", bytes.NewBuffer(jsonData))
	elapsed := time.Since(start)

	if err != nil {
		log.Printf("RASA_ERROR: HTTP request failed - sender=%s, url=%s, duration=%v, error=%v", sender, rasaURL, elapsed, err)
		return nil, fmt.Errorf("error sending request to Rasa: %v", err)
	}
	defer resp.Body.Close()

	log.Printf("RASA_RESPONSE: status=%d, duration=%v", resp.StatusCode, elapsed)

	body, err := ioutil.ReadAll(resp.Body)
	if err != nil {
		log.Printf("RASA_ERROR: Failed to read response body - sender=%s, error=%v", sender, err)
		return nil, fmt.Errorf("error reading response: %v", err)
	}

	if resp.StatusCode != http.StatusOK {
		log.Printf("RASA_ERROR: Non-200 status - sender=%s, status=%d, duration=%v, error_body=%s", sender, resp.StatusCode, elapsed, string(body))
		return nil, fmt.Errorf("rasa returned status %d: %s", resp.StatusCode, string(body))
	}

	log.Printf("RASA_RAW_RESPONSE: body=%s", string(body))

	var rasaResponses []RasaResponse
	if err := json.Unmarshal(body, &rasaResponses); err != nil {
		log.Printf("RASA_ERROR: Failed to unmarshal response - sender=%s, body=%s, error=%v", sender, string(body), err)
		return nil, fmt.Errorf("error unmarshaling response: %v", err)
	}

	log.Printf("RASA_SUCCESS: sender=%s, responses_count=%d, duration=%v", sender, len(rasaResponses), elapsed)
	for i, resp := range rasaResponses {
		log.Printf("RASA_RESPONSE_ITEM: sender=%s, index=%d, text=%s", sender, i, resp.Text)
	}

	return rasaResponses, nil
}

func CheckRasaHealth(rasaURL string, timeout int) error {
	log.Printf("RASA_HEALTH_CHECK: url=%s", rasaURL)

	client := &http.Client{
		Timeout: time.Duration(timeout) * time.Second,
	}

	resp, err := client.Get(rasaURL)
	if err != nil {
		log.Printf("RASA_HEALTH_ERROR: Cannot connect to Rasa - url=%s, error=%v", rasaURL, err)
		return fmt.Errorf("cannot connect to Rasa: %v", err)
	}
	defer resp.Body.Close()

	body, _ := ioutil.ReadAll(resp.Body)
	log.Printf("RASA_HEALTH_RESPONSE: status=%d, body=%s", resp.StatusCode, string(body))

	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("Rasa health check failed with status %d", resp.StatusCode)
	}

	log.Printf("RASA_HEALTH_OK: Rasa is running")
	return nil
}

func HandleChat(c *gin.Context) {
	clientIP := c.ClientIP()
	sessionID := c.GetHeader("X-Session-ID")
	log.Printf("CHAT_REQUEST: client_ip=%s, session_id=%s", clientIP, sessionID)

	var req ChatRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		log.Printf("CHAT_ERROR: Invalid JSON format - client_ip=%s, error=%v", clientIP, err)
		c.JSON(http.StatusBadRequest, ChatResponse{
			Status: "error",
			Error:  "Invalid request format",
		})
		return
	}

	config := LoadConfig()

	if req.Sender == "" {
		req.Sender = "user"
	}

	log.Printf("CHAT_PROCESSING: client_ip=%s, sender=%s, message_length=%d, asl=%s, asl_id=%s, user_id=%s",
		clientIP, req.Sender, len(req.Message), req.ASL, req.ASLID, req.UserID)

	// Prepare context for Rasa - prioritize asl_name (ASL) over asl_id
	context := make(map[string]interface{})
	if req.ASL != "" {
		context["asl"] = req.ASL
	} else if req.ASLID != "" {
		context["asl_id"] = req.ASLID
	}
	if req.UserID != "" {
		context["user_id"] = req.UserID
	}
	if req.CodiceFiscale != "" {
		context["codice_fiscale"] = req.CodiceFiscale
	}
	if req.Username != "" {
		context["username"] = req.Username
	}

	// Check Rasa health before sending message
	if err := CheckRasaHealth(config.Rasa.URL, config.Rasa.Timeout); err != nil {
		log.Printf("CHAT_ERROR: Rasa health check failed - client_ip=%s, sender=%s, error=%v", clientIP, req.Sender, err)
		c.JSON(http.StatusServiceUnavailable, ChatResponse{
			Status: "error",
			Error:  fmt.Sprintf("Rasa service unavailable: %v", err),
		})
		return
	}

	start := time.Now()
	responses, err := SendToRasa(req.Message, req.Sender, config.Rasa.URL, config.Rasa.Timeout, context)
	totalDuration := time.Since(start)

	if err != nil {
		log.Printf("CHAT_ERROR: Rasa communication failed - client_ip=%s, sender=%s, duration=%v, error=%v", clientIP, req.Sender, totalDuration, err)
		c.JSON(http.StatusInternalServerError, ChatResponse{
			Status: "error",
			Error:  fmt.Sprintf("Error communicating with Rasa: %v", err),
		})
		return
	}

	if len(responses) == 0 {
		log.Printf("CHAT_WARNING: Empty response from Rasa - client_ip=%s, sender=%s, duration=%v", clientIP, req.Sender, totalDuration)
		c.JSON(http.StatusOK, ChatResponse{
			Message: "Sorry, I didn't understand that.",
			Status:  "success",
		})
		return
	}

	responseText := responses[0].Text
	for i := 1; i < len(responses); i++ {
		responseText += " " + responses[i].Text
	}

	log.Printf("CHAT_SUCCESS: client_ip=%s, sender=%s, response_length=%d, total_duration=%v", clientIP, req.Sender, len(responseText), totalDuration)

	c.JSON(http.StatusOK, ChatResponse{
		Message: responseText,
		Status:  "success",
	})
}

func HandlePredefinedQuestions(c *gin.Context) {
	config := LoadConfig()

	log.Printf("PREDEFINED_QUESTIONS_REQUEST: client_ip=%s", c.ClientIP())

	c.JSON(http.StatusOK, gin.H{
		"questions": config.PredefinedQuestions,
		"status":    "success",
	})
}

// Debug mode structures
type RasaParseResponse struct {
	Text   string                   `json:"text"`
	Intent map[string]interface{}   `json:"intent"`
	Entities []map[string]interface{} `json:"entities"`
}

type RasaTrackerResponse struct {
	ConversationID string                 `json:"sender_id"`
	Slots          map[string]interface{} `json:"slots"`
	LatestMessage  map[string]interface{} `json:"latest_message"`
	Events         []map[string]interface{} `json:"events"`
}

type DebugChatRequest struct {
	Message       string `json:"message"`
	Sender        string `json:"sender"`
	ASL           string `json:"asl,omitempty"`
	ASLID         string `json:"asl_id,omitempty"`
	UserID        string `json:"user_id,omitempty"`
	CodiceFiscale string `json:"codice_fiscale,omitempty"`
	Username      string `json:"username,omitempty"`
}

type DebugChatResponse struct {
	Message    string                   `json:"message"`
	Status     string                   `json:"status"`
	Error      string                   `json:"error,omitempty"`
	Intent     map[string]interface{}   `json:"intent,omitempty"`
	Entities   []map[string]interface{} `json:"entities,omitempty"`
	Slots      map[string]interface{}   `json:"slots,omitempty"`
	Metadata   map[string]interface{}   `json:"metadata,omitempty"`
	Confidence float64                  `json:"confidence,omitempty"`
}

// ParseMessage calls Rasa /model/parse endpoint to get NLU predictions
func ParseMessage(message, rasaURL string, timeout int, context map[string]interface{}) (*RasaParseResponse, error) {
	fullURL := rasaURL + "/model/parse"

	payload := map[string]interface{}{
		"text": message,
	}
	if context != nil && len(context) > 0 {
		payload["metadata"] = context
	}

	jsonData, err := json.Marshal(payload)
	if err != nil {
		return nil, fmt.Errorf("error marshaling parse request: %v", err)
	}

	client := &http.Client{
		Timeout: time.Duration(timeout) * time.Second,
	}

	resp, err := client.Post(fullURL, "application/json", bytes.NewBuffer(jsonData))
	if err != nil {
		return nil, fmt.Errorf("error calling parse endpoint: %v", err)
	}
	defer resp.Body.Close()

	body, err := ioutil.ReadAll(resp.Body)
	if err != nil {
		return nil, fmt.Errorf("error reading parse response: %v", err)
	}

	var parseResp RasaParseResponse
	if err := json.Unmarshal(body, &parseResp); err != nil {
		return nil, fmt.Errorf("error unmarshaling parse response: %v", err)
	}

	return &parseResp, nil
}

// GetTracker retrieves conversation tracker from Rasa
func GetTracker(sender, rasaURL string, timeout int) (*RasaTrackerResponse, error) {
	fullURL := fmt.Sprintf("%s/conversations/%s/tracker", rasaURL, sender)

	client := &http.Client{
		Timeout: time.Duration(timeout) * time.Second,
	}

	resp, err := client.Get(fullURL)
	if err != nil {
		return nil, fmt.Errorf("error getting tracker: %v", err)
	}
	defer resp.Body.Close()

	body, err := ioutil.ReadAll(resp.Body)
	if err != nil {
		return nil, fmt.Errorf("error reading tracker response: %v", err)
	}

	var trackerResp RasaTrackerResponse
	if err := json.Unmarshal(body, &trackerResp); err != nil {
		return nil, fmt.Errorf("error unmarshaling tracker response: %v", err)
	}

	return &trackerResp, nil
}

// HandleDebugChat handles chat requests with debug information
func HandleDebugChat(c *gin.Context) {
	config := LoadConfig()
	clientIP := c.ClientIP()

	var req DebugChatRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		log.Printf("DEBUG_CHAT_ERROR: Invalid request - client_ip=%s, error=%v", clientIP, err)
		c.JSON(http.StatusBadRequest, DebugChatResponse{
			Status: "error",
			Error:  "Invalid request format",
		})
		return
	}

	if req.Sender == "" {
		req.Sender = "debug_user"
	}

	log.Printf("DEBUG_CHAT_REQUEST: client_ip=%s, sender=%s, message=%s", clientIP, req.Sender, req.Message)

	// Build context
	context := map[string]interface{}{
		"asl":            req.ASL,
		"asl_id":         req.ASLID,
		"user_id":        req.UserID,
		"codice_fiscale": req.CodiceFiscale,
		"username":       req.Username,
	}

	// Step 1: Parse message to get NLU predictions
	parseResp, err := ParseMessage(req.Message, config.Rasa.URL, config.Rasa.Timeout, context)
	if err != nil {
		log.Printf("DEBUG_CHAT_ERROR: Parse failed - error=%v", err)
		c.JSON(http.StatusInternalServerError, DebugChatResponse{
			Status: "error",
			Error:  fmt.Sprintf("Failed to parse message: %v", err),
		})
		return
	}

	// Step 2: Send message to Rasa to get response
	responses, err := SendToRasa(req.Message, req.Sender, config.Rasa.URL, config.Rasa.Timeout, context)
	if err != nil {
		log.Printf("DEBUG_CHAT_ERROR: Rasa request failed - error=%v", err)
		c.JSON(http.StatusInternalServerError, DebugChatResponse{
			Status: "error",
			Error:  fmt.Sprintf("Failed to send message: %v", err),
		})
		return
	}

	// Step 3: Get tracker to retrieve current slots
	trackerResp, err := GetTracker(req.Sender, config.Rasa.URL, config.Rasa.Timeout)
	if err != nil {
		log.Printf("DEBUG_CHAT_WARN: Failed to get tracker - error=%v", err)
		// Continue without tracker data
	}

	// Combine responses
	responseText := ""
	if len(responses) > 0 {
		responseText = responses[0].Text
		for i := 1; i < len(responses); i++ {
			responseText += " " + responses[i].Text
		}
	}

	// Extract confidence
	confidence := 0.0
	if intentData, ok := parseResp.Intent["confidence"].(float64); ok {
		confidence = intentData
	}

	// Prepare debug response
	debugResp := DebugChatResponse{
		Message:    responseText,
		Status:     "success",
		Intent:     parseResp.Intent,
		Entities:   parseResp.Entities,
		Confidence: confidence,
		Metadata:   context,
	}

	if trackerResp != nil {
		debugResp.Slots = trackerResp.Slots
	}

	log.Printf("DEBUG_CHAT_SUCCESS: sender=%s, intent=%v, confidence=%.2f, entities=%d",
		req.Sender, parseResp.Intent["name"], confidence, len(parseResp.Entities))

	c.JSON(http.StatusOK, debugResp)
}