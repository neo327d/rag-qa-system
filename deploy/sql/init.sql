-- RAG 智能问答系统 数据库初始化脚本
-- MySQL 8.0+

CREATE DATABASE IF NOT EXISTS rag_qa
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE rag_qa;

-- ===================== 用户表 =====================
CREATE TABLE IF NOT EXISTS user (
    id            BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    username      VARCHAR(50) NOT NULL COMMENT '用户名',
    password_hash VARCHAR(255) NOT NULL COMMENT 'bcrypt加密密码',
    email         VARCHAR(100) DEFAULT NULL COMMENT '邮箱',
    nickname      VARCHAR(50) DEFAULT NULL COMMENT '昵称',
    avatar        VARCHAR(500) DEFAULT NULL COMMENT '头像URL',
    role          ENUM('admin','user') NOT NULL DEFAULT 'user' COMMENT '角色',
    status        TINYINT(1) NOT NULL DEFAULT 1 COMMENT '0-禁用 1-启用',
    last_login_at DATETIME DEFAULT NULL COMMENT '最后登录时间',
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY uk_username (username),
    INDEX idx_role_status (role, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- ===================== 文档分类表 =====================
CREATE TABLE IF NOT EXISTS document_category (
    id         BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    name       VARCHAR(50) NOT NULL COMMENT '分类名称',
    parent_id  BIGINT DEFAULT 0 COMMENT '父分类ID',
    sort_order INT DEFAULT 0 COMMENT '排序序号',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_parent (parent_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文档分类表';

-- ===================== 文档表 =====================
CREATE TABLE IF NOT EXISTS document (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    filename    VARCHAR(255) NOT NULL COMMENT '原始文件名',
    file_path   VARCHAR(500) NOT NULL COMMENT '存储路径',
    file_size   BIGINT DEFAULT 0 COMMENT '文件大小(字节)',
    file_type   VARCHAR(20) NOT NULL COMMENT 'pdf/docx',
    category_id BIGINT DEFAULT NULL COMMENT '分类ID',
    status      ENUM('pending','processing','done','failed') NOT NULL DEFAULT 'pending' COMMENT '解析状态',
    chunk_count INT DEFAULT 0 COMMENT 'Chunk数量',
    error_msg   TEXT COMMENT '失败原因',
    uploaded_by BIGINT DEFAULT NULL COMMENT '上传者ID',
    is_deleted  TINYINT(1) DEFAULT 0 COMMENT '0-正常 1-已删',
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (category_id) REFERENCES document_category(id),
    FOREIGN KEY (uploaded_by) REFERENCES user(id),
    INDEX idx_status (status),
    INDEX idx_category (category_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文档表';

-- ===================== 聊天历史表 =====================
CREATE TABLE IF NOT EXISTS chat_history (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    user_id     BIGINT NOT NULL COMMENT '用户ID',
    question    TEXT NOT NULL COMMENT '问题',
    answer      LONGTEXT COMMENT '回答',
    sources     JSON COMMENT '引用来源',
    feedback    TINYINT DEFAULT NULL COMMENT '1-点赞 2-点踩',
    duration_ms INT DEFAULT 0 COMMENT '响应时长(毫秒)',
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (user_id) REFERENCES user(id),
    INDEX idx_user (user_id),
    INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='聊天历史表';

-- ===================== 系统配置表 =====================
CREATE TABLE IF NOT EXISTS system_config (
    id           BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    config_key   VARCHAR(100) NOT NULL COMMENT '配置键',
    config_value TEXT NOT NULL COMMENT '配置值',
    description  VARCHAR(255) DEFAULT NULL COMMENT '配置说明',
    updated_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY uk_config_key (config_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统配置表';

-- ===================== 初始化数据 =====================
INSERT INTO user (username, password_hash, nickname, role) VALUES
('admin', '$2b$10$8K1p/a0dL1LXMIgoEDFrwOfMQkfAjkMBcGm6OgBsVEevQJ3oQm0iK', '系统管理员', 'admin');

INSERT INTO document_category (name, parent_id, sort_order) VALUES
('技术文档', 0, 1),
('产品手册', 0, 2),
('制度文件', 0, 3);

INSERT INTO system_config (config_key, config_value, description) VALUES
('llm.temperature', '0.7', '大模型温度参数'),
('llm.max_tokens', '2048', '最大生成Token数'),
('llm.top_p', '0.9', 'Top-P采样参数'),
('retrieval.top_k', '5', '向量检索Top-K'),
('retrieval.threshold', '0.75', '相似度阈值'),
('chroma.host', 'localhost', 'ChromaDB主机'),
('chroma.port', '8001', 'ChromaDB端口'),
('neo4j.uri', 'bolt://localhost:7687', 'Neo4j URI'),
('neo4j.user', 'neo4j', 'Neo4j用户名'),
('neo4j.password', 'neo4j123', 'Neo4j密码');
