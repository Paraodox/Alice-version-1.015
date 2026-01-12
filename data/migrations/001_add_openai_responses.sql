
-- Migración para agregar soporte de respuestas OpenAI en Alice v1.015+
-- Esta migración es opcional y solo se ejecuta si OpenAI está habilitado

-- Tabla para almacenar respuestas de OpenAI para aprendizaje
CREATE TABLE IF NOT EXISTS openai_responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_message TEXT NOT NULL,
    alice_attempt TEXT,
    openai_response TEXT NOT NULL,
    confidence_score REAL DEFAULT 0.0,
    tokens_used INTEGER DEFAULT 0,
    model_used TEXT DEFAULT 'gpt-3.5-turbo',
    timestamp REAL NOT NULL,
    context_data TEXT, -- JSON con contexto adicional
    learned BOOLEAN DEFAULT FALSE, -- Si Alice ya aprendió de esta respuesta
    quality_rating INTEGER DEFAULT 0, -- Rating de calidad (1-5)
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Índices para optimizar consultas
CREATE INDEX IF NOT EXISTS idx_openai_responses_timestamp ON openai_responses(timestamp);
CREATE INDEX IF NOT EXISTS idx_openai_responses_learned ON openai_responses(learned);
CREATE INDEX IF NOT EXISTS idx_openai_responses_quality ON openai_responses(quality_rating);

-- Tabla para estadísticas de uso de OpenAI
CREATE TABLE IF NOT EXISTS openai_usage_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL, -- YYYY-MM-DD
    total_requests INTEGER DEFAULT 0,
    successful_requests INTEGER DEFAULT 0,
    failed_requests INTEGER DEFAULT 0,
    total_tokens INTEGER DEFAULT 0,
    cost_estimate REAL DEFAULT 0.0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Índice para estadísticas por fecha
CREATE UNIQUE INDEX IF NOT EXISTS idx_openai_usage_date ON openai_usage_stats(date);

-- Tabla para comandos generados automáticamente por OpenAI
CREATE TABLE IF NOT EXISTS openai_generated_commands (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    command_name TEXT NOT NULL,
    command_description TEXT,
    command_code TEXT NOT NULL,
    user_request TEXT NOT NULL,
    openai_response TEXT NOT NULL,
    validation_status TEXT DEFAULT 'pending', -- pending, validated, failed, active
    test_results TEXT, -- JSON con resultados de testing
    usage_count INTEGER DEFAULT 0,
    last_used REAL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    activated_at DATETIME
);

-- Índices para comandos generados
CREATE INDEX IF NOT EXISTS idx_openai_commands_status ON openai_generated_commands(validation_status);
CREATE INDEX IF NOT EXISTS idx_openai_commands_name ON openai_generated_commands(command_name);

-- Tabla para patrones de aprendizaje extraídos de OpenAI
CREATE TABLE IF NOT EXISTS openai_learning_patterns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pattern_type TEXT NOT NULL, -- 'response_style', 'knowledge', 'behavior', etc.
    pattern_data TEXT NOT NULL, -- JSON con el patrón extraído
    source_response_id INTEGER, -- FK a openai_responses
    confidence REAL DEFAULT 0.0,
    applied BOOLEAN DEFAULT FALSE,
    effectiveness_score REAL DEFAULT 0.0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    applied_at DATETIME,
    FOREIGN KEY (source_response_id) REFERENCES openai_responses(id)
);

-- Índices para patrones de aprendizaje
CREATE INDEX IF NOT EXISTS idx_openai_patterns_type ON openai_learning_patterns(pattern_type);
CREATE INDEX IF NOT EXISTS idx_openai_patterns_applied ON openai_learning_patterns(applied);

-- Vista para análisis de efectividad de OpenAI
CREATE VIEW IF NOT EXISTS openai_effectiveness_view AS
SELECT 
    DATE(datetime(timestamp, 'unixepoch')) as date,
    COUNT(*) as total_responses,
    AVG(confidence_score) as avg_confidence,
    AVG(quality_rating) as avg_quality,
    SUM(tokens_used) as total_tokens,
    COUNT(CASE WHEN learned = 1 THEN 1 END) as learned_responses
FROM openai_responses
GROUP BY DATE(datetime(timestamp, 'unixepoch'))
ORDER BY date DESC;

-- Trigger para actualizar estadísticas automáticamente
CREATE TRIGGER IF NOT EXISTS update_openai_stats
AFTER INSERT ON openai_responses
BEGIN
    INSERT OR REPLACE INTO openai_usage_stats (
        date, 
        total_requests, 
        successful_requests, 
        total_tokens,
        updated_at
    )
    VALUES (
        DATE('now'),
        COALESCE((SELECT total_requests FROM openai_usage_stats WHERE date = DATE('now')), 0) + 1,
        COALESCE((SELECT successful_requests FROM openai_usage_stats WHERE date = DATE('now')), 0) + 
            CASE WHEN NEW.openai_response != 'Error consultando OpenAI' THEN 1 ELSE 0 END,
        COALESCE((SELECT total_tokens FROM openai_usage_stats WHERE date = DATE('now')), 0) + NEW.tokens_used,
        CURRENT_TIMESTAMP
    );
END;
