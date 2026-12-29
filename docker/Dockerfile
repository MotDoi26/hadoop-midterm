FROM apache/hadoop:3.4.1

USER root

# Prepare persistent storage directories for HDFS and YARN local data
RUN mkdir -p /hadoop/dfs/name /hadoop/dfs/data /hadoop/tmp /opt/hadoop/logs \
    && chown -R hadoop:hadoop /hadoop /opt/hadoop/logs

# Copy custom cluster configuration files
COPY config/core-site.xml /opt/hadoop/etc/hadoop/core-site.xml
COPY config/hdfs-site.xml /opt/hadoop/etc/hadoop/hdfs-site.xml
COPY config/yarn-site.xml /opt/hadoop/etc/hadoop/yarn-site.xml
COPY config/mapred-site.xml /opt/hadoop/etc/hadoop/mapred-site.xml

# Copy entrypoint script and ensure Unix LF line endings
COPY docker/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN sed -i 's/\r$//' /usr/local/bin/entrypoint.sh \
    && chmod +x /usr/local/bin/entrypoint.sh

WORKDIR /opt/hadoop
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
