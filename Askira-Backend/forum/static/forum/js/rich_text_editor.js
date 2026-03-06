/**
 * Rich Text Editor for Forum Posts
 * 
 * This script initializes and configures a rich text editor for forum posts and replies.
 * It uses TinyMCE as the underlying editor with custom configurations for the forum context.
 */

(function() {
    'use strict';

    // Configuration options for the rich text editor
    const editorConfig = {
        // Basic configuration
        selector: '.rich-text-editor',
        height: 300,
        menubar: false,
        branding: false,
        
        // Plugins to include
        plugins: [
            'advlist autolink lists link image charmap print preview anchor',
            'searchreplace visualblocks code fullscreen',
            'insertdatetime media table paste code help wordcount emoticons'
        ],
        
        // Toolbar configuration
        toolbar: 'undo redo | formatselect | ' +
                'bold italic backcolor | alignleft aligncenter ' +
                'alignright alignjustify | bullist numlist outdent indent | ' +
                'removeformat | link image media | emoticons | help',
        
        // Content styling
        content_style: 'body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; font-size: 16px; line-height: 1.5; }',
        
        // File upload handling
        images_upload_url: '/forum/upload-image/',
        automatic_uploads: true,
        file_picker_types: 'image',
        
        // Custom file picker callback
        file_picker_callback: function(callback, value, meta) {
            // Create file input
            const input = document.createElement('input');
            input.setAttribute('type', 'file');
            input.setAttribute('accept', 'image/*');
            
            // When a file is selected
            input.onchange = function() {
                const file = this.files[0];
                
                // Create a FormData instance
                const formData = new FormData();
                formData.append('file', file);
                
                // Create an XMLHttpRequest
                const xhr = new XMLHttpRequest();
                xhr.open('POST', '/forum/upload-image/');
                
                // CSRF token handling for Django
                const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
                xhr.setRequestHeader('X-CSRFToken', csrfToken);
                
                // Track upload progress
                xhr.upload.onprogress = function(e) {
                    console.log(`Upload progress: ${Math.round((e.loaded / e.total) * 100)}%`);
                };
                
                // Handle response
                xhr.onload = function() {
                    if (xhr.status === 200) {
                        const response = JSON.parse(xhr.responseText);
                        callback(response.location, { alt: response.alt || file.name });
                    } else {
                        console.error('Upload failed');
                        alert('Image upload failed. Please try again.');
                    }
                };
                
                // Send the request
                xhr.send(formData);
            };
            
            // Trigger file selection
            input.click();
        },
        
        // Paste handling
        paste_data_images: true,
        
        // URL handling
        convert_urls: true,
        relative_urls: false,
        remove_script_host: false,
        
        // Mention functionality for forum users
        mentions: {
            delimiter: '@',
            source: function(query, process) {
                // Fetch users matching the query
                fetch(`/forum/api/users/?search=${encodeURIComponent(query)}`)
                    .then(response => response.json())
                    .then(data => {
                        process(data.map(user => ({
                            id: user.id,
                            name: user.username,
                            avatar: user.avatar_url
                        })));
                    })
                    .catch(error => console.error('Error fetching users:', error));
            },
            insert: function(item) {
                return `<a href="/users/profile/${item.id}/" class="mention">@${item.name}</a>`;
            }
        },
        
        // Setup callback
        setup: function(editor) {
            // Add custom buttons or functionality here
            
            // Example: Add a button for inserting code snippets
            editor.ui.registry.addButton('codeblock', {
                icon: 'code-sample',
                tooltip: 'Insert code block',
                onAction: function() {
                    editor.insertContent('<pre><code class="language-javascript">// Your code here</code></pre>');
                }
            });
            
            // Handle editor initialization
            editor.on('init', function() {
                console.log('Rich text editor initialized');
                
                // Focus the editor if it's empty and the form is for a new post
                if (editor.getContent() === '' && document.querySelector('form.new-thread-form')) {
                    editor.focus();
                }
            });
            
            // Handle content changes
            editor.on('change', function() {
                // Enable/disable submit button based on content
                const submitBtn = document.querySelector('button[type="submit"]');
                if (submitBtn) {
                    submitBtn.disabled = editor.getContent().trim() === '';
                }
                
                // Auto-save draft
                saveDraft(editor.getContent());
            });
        }
    };
    
    // Function to save draft content
    function saveDraft(content) {
        // Get the form ID or thread ID to identify the draft
        const formElement = document.querySelector('form.thread-form, form.reply-form');
        if (!formElement) return;
        
        const draftKey = formElement.dataset.draftKey || 'forum_draft';
        const draftData = {
            content: content,
            timestamp: new Date().toISOString(),
            formId: formElement.id
        };
        
        // Save to localStorage
        localStorage.setItem(draftKey, JSON.stringify(draftData));
        
        // Optionally, save to server
        if (formElement.dataset.autosaveUrl) {
            const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
            
            fetch(formElement.dataset.autosaveUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken
                },
                body: JSON.stringify(draftData)
            })
            .then(response => response.json())
            .then(data => {
                console.log('Draft saved to server:', data);
            })
            .catch(error => {
                console.error('Error saving draft:', error);
            });
        }
    }
    
    // Function to load draft content
    function loadDraft() {
        const formElement = document.querySelector('form.thread-form, form.reply-form');
        if (!formElement) return;
        
        const draftKey = formElement.dataset.draftKey || 'forum_draft';
        const savedDraft = localStorage.getItem(draftKey);
        
        if (savedDraft) {
            try {
                const draftData = JSON.parse(savedDraft);
                
                // Check if the draft is for the current form
                if (draftData.formId === formElement.id) {
                    // Ask user if they want to restore the draft
                    const draftTimestamp = new Date(draftData.timestamp);
                    const formattedDate = draftTimestamp.toLocaleString();
                    
                    const restoreDraft = confirm(`Would you like to restore your draft from ${formattedDate}?`);
                    
                    if (restoreDraft) {
                        // Wait for TinyMCE to initialize
                        const checkEditor = setInterval(() => {
                            const editor = tinymce.get(formElement.querySelector('.rich-text-editor').id);
                            if (editor) {
                                editor.setContent(draftData.content);
                                clearInterval(checkEditor);
                            }
                        }, 100);
                    } else {
                        // Clear the draft if user doesn't want to restore
                        localStorage.removeItem(draftKey);
                    }
                }
            } catch (e) {
                console.error('Error parsing draft data:', e);
            }
        }
    }
    
    // Initialize the editor when the DOM is ready
    document.addEventListener('DOMContentLoaded', function() {
        // Check if TinyMCE is available
        if (typeof tinymce !== 'undefined') {
            // Initialize TinyMCE with our configuration
            tinymce.init(editorConfig);
            
            // Load any saved drafts
            loadDraft();
            
            // Handle form submission
            const forms = document.querySelectorAll('form.thread-form, form.reply-form');
            forms.forEach(form => {
                form.addEventListener('submit', function() {
                    // Clear the draft when the form is submitted
                    const draftKey = form.dataset.draftKey || 'forum_draft';
                    localStorage.removeItem(draftKey);
                });
            });
        } else {
            console.error('TinyMCE not loaded. Make sure to include the TinyMCE library.');
            
            // Fallback to basic textarea if TinyMCE is not available
            document.querySelectorAll('.rich-text-editor').forEach(textarea => {
                textarea.style.display = 'block';
                textarea.style.height = '300px';
                textarea.style.width = '100%';
            });
        }
    });
})();