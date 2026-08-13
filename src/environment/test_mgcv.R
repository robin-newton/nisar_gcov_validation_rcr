library(mgcv)

set.seed(42)

n <- 250

test_data <- data.frame(
  x = runif(n, min = 0, max = 1)
)

test_data$y <- (
  sin(2 * pi * test_data$x) +
  rnorm(n, mean = 0, sd = 0.20)
)

model <-gam(
  y ~ s(x),
  data = test_data,
  method = "REML"
)

if (!inherits(model, "gam")) {
  stop("the fitted object is not an mgcv GAM")
}

predictions <- predict(model, newdata = test_data)

if (length(predictions) != nrow(test_data)) {
  stop("the model did not return the expected number of predictions")
}

cat("R version:", R.version.string, "\n")
cat("mgcv version:", as.character(packageVersion("mgcv")), "\n")
cat("Model class:", class(model)[1], "\n")
cat("mgcv smoke test: PASS\n")