NAME = run_tests
CC = cc
CFLAGS = -Wall -Wextra -Werror
export CCACHE_DISABLE ?= 1

PRINTF_DIR ?= $(shell [ -d "../../../programming-fundamentals/01-00-printf" ] && echo "$$(cd ../../../programming-fundamentals/01-00-printf && pwd)" || echo "$$(cd ../../../libftprintf 2>/dev/null && pwd || echo ../../../libftprintf)")

CANDIDATE_SRCS = $(shell find $(PRINTF_DIR) -type f -name "*.c" -not -name "main.c" -not -path '*/.*' 2>/dev/null)
CANDIDATE_HDRS = $(shell find $(PRINTF_DIR) -type f -name "*.h" -not -path '*/.*' 2>/dev/null)
CANDIDATE_INC_DIRS = $(sort $(dir $(CANDIDATE_HDRS)))
CANDIDATE_INCLUDES = $(addprefix -I,$(CANDIDATE_INC_DIRS))

SRCS = printf_tests.c $(CANDIDATE_SRCS)
DEPS = $(wildcard *.h) $(CANDIDATE_HDRS)

all: $(NAME)
	@if [ -f "$(PRINTF_DIR)/.wip" ]; then \
		echo "⚠️  [WIP] $(PRINTF_DIR) en cours de développement - tests informatifs"; \
		./$(NAME) || true; \
	else \
		./$(NAME); \
	fi

$(NAME): $(SRCS) $(DEPS)
	@if [ -z "$(CANDIDATE_SRCS)" ]; then \
		echo "❌ Erreur: Aucun fichier .c trouvé dans '$(PRINTF_DIR)'"; \
		exit 1; \
	fi
	@$(CC) $(CFLAGS) $(SRCS) -I$(PRINTF_DIR) $(CANDIDATE_INCLUDES) -I. -o $(NAME)

valgrind: $(NAME)
	@if [ -f "$(PRINTF_DIR)/.wip" ]; then \
		echo "⚠️  [WIP] $(PRINTF_DIR) en cours de développement - valgrind informatif"; \
		valgrind --leak-check=full --show-leak-kinds=all --track-origins=yes ./$(NAME) || true; \
	else \
		valgrind --leak-check=full --show-leak-kinds=all --track-origins=yes ./$(NAME); \
	fi

clean:
	@rm -f $(NAME)

fclean: clean

re: fclean all

.PHONY: all valgrind clean fclean re
