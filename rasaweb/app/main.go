package main

import (
	"html/template"
	"log"
	"net/http"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
)

func buildHierarchyHTML(descrizione string) template.HTML {
	if descrizione == "" {
		return ""
	}

	// Split by "->" separator
	parts := strings.Split(descrizione, "->")
	if len(parts) == 0 {
		return ""
	}

	// Build nested <ul><li> structure
	var html strings.Builder
	for i, part := range parts {
		part = strings.TrimSpace(part)
		html.WriteString("<li>")
		html.WriteString(part)
		if i < len(parts)-1 {
			html.WriteString("<ul>\n")
		}
	}

	// Close all nested tags (close </li> for last element, then close all </ul></li> pairs)
	html.WriteString("</li>")
	for i := len(parts) - 2; i >= 0; i-- {
		html.WriteString("</ul></li>")
	}

	return template.HTML(html.String())
}

func main() {
	config := LoadConfig()

	r := gin.Default()

	r.LoadHTMLGlob("template/*")

	// Base path for reverse proxy
	basePath := "/gias/webchat"

	// Group routes under base path
	api := r.Group(basePath)
	api.Static("/static", "./statics")

	api.GET("/", func(c *gin.Context) {
		// Parse query parameters
		userIDStr := c.Query("user_id")
		aslID := c.Query("asl_id")
		aslName := c.Query("asl_name")
		codiceFiscale := c.Query("codice_fiscale")
		username := c.Query("username")

		log.Printf("INDEX_REQUEST: user_id=%s, asl_id=%s, asl_name=%s, codice_fiscale=%s, username=%s, client_ip=%s",
			userIDStr, aslID, aslName, codiceFiscale, username, c.ClientIP())

		// Default template data
		templateData := gin.H{
			"title":          "Assistente Gisa",
			"user":           nil,
			"welcomeMessage": config.UI.WelcomeMessage,
			"basePath":       basePath,
			"queryParams": gin.H{
				"asl_id":         aslID,
				"asl_name":       aslName,
				"user_id":        userIDStr,
				"codice_fiscale": codiceFiscale,
				"username":       username,
			},
		}

		// If user_id is provided, try to load user data
		if userIDStr != "" {
			if userID, err := strconv.Atoi(userIDStr); err == nil {
				if personale, err := GetPersonaleByUserID(userID); err == nil {
					// Use asl_name from query string if available, otherwise use ASL from CSV
					userASL := personale.ASL
					if aslName != "" {
						userASL = aslName
					}

					// Build hierarchical HTML from descrizione field
					hierarchy := buildHierarchyHTML(personale.Descrizione)

					templateData["user"] = gin.H{
						"user_id":        userID,
						"namefirst":      personale.NameFirst,
						"namelast":       personale.NameLast,
						"descrizione":    personale.Descrizione,
						"asl":            userASL,
						"codice_fiscale": personale.CodiceFiscale,
						"hierarchy":      hierarchy,
					}
					log.Printf("USER_DATA_LOADED: user_id=%d, name=%s %s", userID, personale.NameFirst, personale.NameLast)
				} else {
					log.Printf("USER_DATA_ERROR: user_id=%d, error=%v", userID, err)
				}
			} else {
				log.Printf("USER_ID_PARSE_ERROR: user_id=%s, error=%v", userIDStr, err)
			}
		}

		c.HTML(http.StatusOK, "index.html", templateData)
	})

	api.POST("/chat", HandleChat)
	api.GET("/api/predefined-questions", HandlePredefinedQuestions)

	// Debug mode endpoints
	api.GET("/debug", func(c *gin.Context) {
		// Parse query parameters (same as main page)
		userIDStr := c.Query("user_id")
		aslID := c.Query("asl_id")
		aslName := c.Query("asl_name")
		codiceFiscale := c.Query("codice_fiscale")
		username := c.Query("username")

		log.Printf("DEBUG_PAGE_REQUEST: user_id=%s, asl_id=%s, asl_name=%s, client_ip=%s",
			userIDStr, aslID, aslName, c.ClientIP())

		// Default template data
		templateData := gin.H{
			"title":          "Assistente Gias - Debug Mode",
			"user":           nil,
			"welcomeMessage": "Modalità Debug Attiva - Visualizza Intent, Entities e Slot",
			"basePath":       basePath,
			"queryParams": gin.H{
				"asl_id":         aslID,
				"asl_name":       aslName,
				"user_id":        userIDStr,
				"codice_fiscale": codiceFiscale,
				"username":       username,
			},
		}

		// Load user data if user_id provided
		if userIDStr != "" {
			if userID, err := strconv.Atoi(userIDStr); err == nil {
				if personale, err := GetPersonaleByUserID(userID); err == nil {
					userASL := personale.ASL
					if aslName != "" {
						userASL = aslName
					}

					hierarchy := buildHierarchyHTML(personale.Descrizione)

					templateData["user"] = gin.H{
						"user_id":        userID,
						"namefirst":      personale.NameFirst,
						"namelast":       personale.NameLast,
						"descrizione":    personale.Descrizione,
						"asl":            userASL,
						"codice_fiscale": personale.CodiceFiscale,
						"hierarchy":      hierarchy,
					}
					log.Printf("DEBUG_USER_DATA_LOADED: user_id=%d, name=%s %s", userID, personale.NameFirst, personale.NameLast)
				}
			}
		}

		c.HTML(http.StatusOK, "debug.html", templateData)
	})
	api.POST("/debug/chat", HandleDebugChat)

	port := config.Server.Port
	if port == "" {
		port = "8080"
	}

	log.Printf("Server starting on port %s", port)
	if err := r.Run(":" + port); err != nil {
		log.Fatal("Failed to start server:", err)
	}
}
